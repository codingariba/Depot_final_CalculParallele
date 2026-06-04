import queue
import time
import json
import pathlib
import logging

from src.events import Event
from src.source import EventSource
from src.processor import StreamProcessor
from src.attendance import AttendanceSystem

# ---------------- LOGGING ----------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("main")

# ---------------- MAIN ----------------
def main():

    # Charger dataset
    events = json.loads(pathlib.Path("data/events.json").read_text())

    # Queue
    q = queue.Queue()

    # Modules
    processor = StreamProcessor()
    attendance = AttendanceSystem()

    # Source stream
    source = EventSource(events, q, delay=0.2)
    source.start()

    # ---------------- STREAM LOOP ----------------
    while True:
        raw = q.get()

        if raw is None:
            break

        # Convert event
        event = Event.from_dict(raw)

        # Process streaming
        status, wk = processor.process_event(event)

        # Attendance update
        attendance.process(event, status)

        # Flush windows
        processor.flush_closed_windows()

        # ---------------- LIVE TERMINAL DISPLAY ----------------
        print(
            f"📡 {event.event_id} | "
            f"Matricule={event.matricule} | "
            f"Etablissement={event.etablissement} | "
            f"Type={event.event_type} | "
            f"Status={status} | "
            f"Window={wk}"
        )

    # ---------------- FINAL FLUSH ----------------
    for (mat, wk), ws in processor.state.items():
        processor.flushed_windows.append({
            "matricule": mat,
            "window_start": wk,
            "window_end": wk + 120,
            **ws.to_dict()
        })

    # ---------------- OUTPUT FILES ----------------
    pathlib.Path("outputs").mkdir(exist_ok=True)

    # Attendance output
    pathlib.Path("outputs/attendance.json").write_text(
        json.dumps(
            [r.to_dict() for r in attendance.records.values()],
            indent=2
        )
    )

    # Window aggregates
    pathlib.Path("outputs/windows.json").write_text(
        json.dumps(processor.flushed_windows, indent=2)
    )

    # ---------------- DONE ----------------
    print("\n✅ PIPELINE TERMINÉ AVEC SUCCÈS")
    print("📁 outputs/attendance.json généré")
    print("📁 outputs/windows.json généré")


if __name__ == "__main__":
    main()
import logging
from dataclasses import dataclass

from src.events import Event

logger = logging.getLogger(__name__)

WINDOW_SIZE = 120  # 🔥 FIXED WINDOW

@dataclass
class WindowState:
    entries: int = 0
    exits: int = 0

    def update(self, event: Event):
        if event.event_type == "entry":
            self.entries += 1
        elif event.event_type == "exit":
            self.exits += 1

    def to_dict(self):
        return {
            "entries": self.entries,
            "exits": self.exits,
            "net_presence": self.entries - self.exits
        }


class StreamProcessor:
    def __init__(self):
        self.state = {}  # (matricule, window)
        self.max_event_time = 0.0

        self.late_events = []
        self.dropped_events = []
        self.flushed_windows = []

        self.events_processed = 0

    @property
    def watermark(self):
        return self.max_event_time - 5  # small safety margin

    def _window(self, t):
        return int(t // WINDOW_SIZE) * WINDOW_SIZE

    def process_event(self, event: Event):
        self.events_processed += 1

        wk = self._window(event.event_time)
        window_end = wk + WINDOW_SIZE

        self.max_event_time = max(self.max_event_time, event.event_time)

        lateness = self.watermark - window_end if self.watermark > window_end else 0

        status = "ok"

        # ⛔ lateness rules
        if self.watermark > window_end:
            if lateness > 900:  # 15 min
                self.dropped_events.append({
                    "matricule": event.matricule,
                    "reason": "too-late",
                    "lateness_s": lateness
                })
                return "dropped", wk

            elif lateness > 600:  # 10 min threshold
                self.late_events.append({
                    "matricule": event.matricule,
                    "reason": "late-accepted",
                    "lateness_s": lateness
                })
                status = "late-accepted"

        key = (event.matricule, wk)

        if key not in self.state:
            self.state[key] = WindowState()

        self.state[key].update(event)

        return status, wk

    def flush_closed_windows(self):
        to_flush = []

        for (mat, wk), ws in self.state.items():
            if self.watermark >= wk + WINDOW_SIZE:
                to_flush.append((mat, wk, ws))

        for mat, wk, ws in to_flush:
            self.flushed_windows.append({
                "matricule": mat,
                "window_start": wk,
                "window_end": wk + WINDOW_SIZE,
                **ws.to_dict()
            })

            del self.state[(mat, wk)]
import json
from pathlib import Path
import threading


class Storage:
    def __init__(self, base="outputs"):
        self.base = Path(base)
        self.base.mkdir(exist_ok=True)
        self.lock = threading.Lock()

    def write(self, evt, partition):
        date = evt.event_time[:10]
        site = evt.site_id

        path = self.base / f"date={date}" / f"site={site}" / f"partition={partition}"
        path.mkdir(parents=True, exist_ok=True)

        file = path / "events.jsonl"

        with self.lock:
            with file.open("a", encoding="utf-8") as f:
                f.write(json.dumps(evt.to_dict()) + "\n")
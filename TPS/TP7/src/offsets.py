import json
import threading
from pathlib import Path


class OffsetStore:
    def __init__(self, path="state/offsets.json"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()
        self.data = self._load()

    def _load(self):
        if not self.path.exists():
            return {}

        try:
            data = json.loads(self.path.read_text())
            if not isinstance(data, dict):
                return {}

            cleaned = {}
            for k, v in data.items():
                if isinstance(v, dict):
                    cleaned[k] = v
            return cleaned
        except:
            return {}

    def get(self, group, partition):
        return self.data.get(group, {}).get(str(partition), 0)

    def set_memory(self, group, partition, offset):
        with self.lock:
            self.data.setdefault(group, {})[str(partition)] = offset

    def commit(self, group, partition, offset):
        with self.lock:
            self.data.setdefault(group, {})[str(partition)] = offset
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.data, indent=2))
            tmp.replace(self.path)

    def flush(self, group, partition):
        self.commit(group, partition, self.get(group, partition))
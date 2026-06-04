import json
import os


class OffsetStore:
    def __init__(self, path: str):
        self.path = path
        os.makedirs(os.path.dirname(path), exist_ok=True)

        if not os.path.exists(path):
            with open(path, "w") as f:
                json.dump({}, f)

    def _load(self):
        with open(self.path, "r") as f:
            return json.load(f)

    def _save(self, data):
        with open(self.path, "w") as f:
            json.dump(data, f)

    def get(self, topic: str, default=0):
        return self._load().get(topic, default)

    def commit(self, topic: str, partition: int, offset: int):
        data = self._load()
        data[topic] = offset
        self._save(data)


# Demo usage
store = OffsetStore("state/offsets.json")

for i in range(store.get("agri-stats", 0), 10):
    print(f"processing event {i} on partition 0")
    store.commit("agri-stats", 0, i + 1)

print("resume at offset =", store.get("agri-stats", 0))
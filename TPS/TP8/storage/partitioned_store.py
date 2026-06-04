import os
import json
import time


class PartitionedStore:
    def write(self, event):
        city = event.get("city", "UNKNOWN")

        path = f"data/city={city}"
        os.makedirs(path, exist_ok=True)

        file_path = f"{path}/events.jsonl"

        with open(file_path, "a", encoding="utf-8") as f:
            f.write(json.dumps({
                **event,
                "write_time": time.time()
            }) + "\n")
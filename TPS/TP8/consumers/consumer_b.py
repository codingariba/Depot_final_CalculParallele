import os
import json
import time
from storage.partitioned_store import PartitionedStore


OFFSET_FILE = "offsets/offsets.json"


def load_offsets():
    os.makedirs("offsets", exist_ok=True)
    if not os.path.exists(OFFSET_FILE):
        with open(OFFSET_FILE, "w") as f:
            json.dump({}, f)

    try:
        with open(OFFSET_FILE, "r") as f:
            content = f.read().strip()
            return json.loads(content) if content else {}
    except:
        return {}


def save_offsets(offsets):
    os.makedirs("offsets", exist_ok=True)
    with open(OFFSET_FILE, "w") as f:
        json.dump(offsets, f, indent=2)


class ConsumerB:
    def __init__(self, broker, partition):
        self.broker = broker
        self.partition = partition
        self.offsets = load_offsets()
        self.store = PartitionedStore()
        self.stats = {}

        save_offsets(self.offsets)

    def run(self):
        while True:
            offset = self.offsets.get(self.partition, 0)
            messages = self.broker.consume(self.partition, offset)

            for off, msg in messages:
                self.offsets[self.partition] = off + 1
                save_offsets(self.offsets)

                self.store.write(msg)

                courier = msg["courier_id"]
                self.stats[courier] = self.stats.get(courier, 0) + 1

                print(f"[B] courier={courier} event={msg['event_type']}")

            time.sleep(1)
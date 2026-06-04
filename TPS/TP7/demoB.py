import hashlib
import queue
from dataclasses import dataclass


def partition_of(key: str, n: int) -> int:
    h = hashlib.sha256(key.encode()).digest()
    return int.from_bytes(h[:4], "big") % n


@dataclass
class Broker:
    num_partitions: int

    def __post_init__(self):
        self.partitions = [queue.Queue() for _ in range(self.num_partitions)]

    def publish(self, key: str, value: dict):
        p = partition_of(key, self.num_partitions)
        self.partitions[p].put((p, value))

    def read(self, p: int, timeout=0.5):
        try:
            return self.partitions[p].get(timeout=timeout)
        except queue.Empty:
            return None


# Demo run
b = Broker(4)
b.publish("sensor-1", {"value": 10})

print(b.read(0) or b.read(1) or b.read(2) or b.read(3))
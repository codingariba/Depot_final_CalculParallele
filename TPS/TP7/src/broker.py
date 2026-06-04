import threading
from .partitioner import partition_of


class Broker:
    def __init__(self, num_partitions, key_field):
        self.num_partitions = num_partitions
        self.key_field = key_field
        self.partitions = [[] for _ in range(num_partitions)]
        self.lock = threading.Lock()

    def publish(self, event):
        key = event.partition_key(self.key_field)
        p = partition_of(key, self.num_partitions)

        with self.lock:
            self.partitions[p].append(event)

        return p

    def fetch(self, partition, offset):
        with self.lock:
            if 0 <= offset < len(self.partitions[partition]):
                return self.partitions[partition][offset]
        return None

    def size(self, partition):
        with self.lock:
            return len(self.partitions[partition])
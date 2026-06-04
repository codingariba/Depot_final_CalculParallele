class MiniBroker:
    def __init__(self, partitions=3):
        self.partitions = partitions
        self.topics = {i: [] for i in range(partitions)}
        self.offsets = {i: 0 for i in range(partitions)}

    def publish(self, partition, message):
        offset = self.offsets[partition]
        self.topics[partition].append((offset, message))
        self.offsets[partition] += 1
        return offset

    def consume(self, partition, offset):
        return [m for m in self.topics[partition] if m[0] >= offset]
import time
from collections import defaultdict, deque


class Metrics:
    def __init__(self, broker, offsets, group, window=5):
        self.broker = broker
        self.offsets = offsets
        self.group = group
        self.window = window
        self.history = defaultdict(deque)

    def mark_processed(self, consumer, partition):
        now = time.time()
        dq = self.history[consumer]
        dq.append(now)

        while dq and now - dq[0] > self.window:
            dq.popleft()

    def snapshot(self):
        backlog = {}
        total = 0

        for p in range(self.broker.num_partitions):
            size = self.broker.size(p)
            off = self.offsets.get(self.group, p)
            b = max(0, size - off)
            backlog[p] = b
            total += b

        throughput = {
            c: round(len(dq) / self.window, 2)
            for c, dq in self.history.items()
        }

        return {"backlog": backlog, "lag": total, "throughput": throughput}
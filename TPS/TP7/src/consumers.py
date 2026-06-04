import threading
import time
import logging

log = logging.getLogger("consumers")


def assign(num_partitions, consumer_ids):
    res = {c: [] for c in consumer_ids}
    for p in range(num_partitions):
        res[consumer_ids[p % len(consumer_ids)]].append(p)
    return res


class Consumer(threading.Thread):
    def __init__(self, cid, partitions, broker, offsets,
                 storage, metrics, group,
                 delay_ms, commit_every, stop_event):

        super().__init__(daemon=True)
        self.cid = cid
        self.partitions = partitions
        self.broker = broker
        self.offsets = offsets
        self.storage = storage
        self.metrics = metrics
        self.group = group
        self.delay = delay_ms / 1000
        self.commit_every = commit_every
        self.stop_event = stop_event
        self.counter = {p: 0 for p in partitions}

    def run(self):
        log.info("[%s] assigned partitions: %s", self.cid, self.partitions)

        while not self.stop_event.is_set():
            progressed = False

            for p in self.partitions:
                off = self.offsets.get(self.group, p)
                evt = self.broker.fetch(p, off)

                if evt is None:
                    continue

                self.storage.write(evt, p)
                self.metrics.mark_processed(self.cid, p)

                time.sleep(self.delay)

                new_off = off + 1
                self.counter[p] += 1

                if self.counter[p] % self.commit_every == 0:
                    self.offsets.commit(self.group, p, new_off)
                else:
                    self.offsets.set_memory(self.group, p, new_off)

                progressed = True

            if not progressed:
                time.sleep(0.05)

        for p in self.partitions:
            self.offsets.flush(self.group, p)
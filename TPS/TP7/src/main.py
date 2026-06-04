import argparse
import threading
import time
import random
import logging
from pathlib import Path

from .events import make_random_event
from .broker import Broker
from .offsets import OffsetStore
from .storage import Storage
from .metrics import Metrics
from .consumers import Consumer, assign

# 🔥 LOG FORMAT EXACT PROF
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s :: %(message)s"
)

log = logging.getLogger("main")

# 🔥 HOTSPOT FORT
SENSORS = [f"sensor-{i:02d}" for i in range(1, 5)] + ["sensor-HOT-01"] * 30
SITES = ["SITE-01", "SITE-02", "SITE-03", "SITE-04"]


def producer(broker, stop, rate):
    while not stop.is_set():
        evt = make_random_event(
            random.choice(SENSORS),
            random.choice(SITES)
        )
        broker.publish(evt)
        time.sleep(rate / 1000)


def main():
    p = argparse.ArgumentParser()

    p.add_argument("--partitions", type=int, default=4)
    p.add_argument("--consumers", type=int, default=2)
    p.add_argument("--producer-rate", type=int, default=5)
    p.add_argument("--consumer-delay", type=int, default=80)
    p.add_argument("--commit-every", type=int, default=5)
    p.add_argument("--duration", type=int, default=30)
    p.add_argument("--group", default="agri-stats")

    args = p.parse_args()

    Path("logs").mkdir(exist_ok=True)
    Path("state").mkdir(exist_ok=True)
    Path("outputs").mkdir(exist_ok=True)

    broker = Broker(args.partitions, "sensor_id")
    offsets = OffsetStore()
    storage = Storage()
    metrics = Metrics(broker, offsets, args.group)

    consumer_ids = [f"C{i}" for i in range(args.consumers)]
    assignment = assign(args.partitions, consumer_ids)

    log.info("assignment: %s", assignment)

    stop = threading.Event()

    consumers = []
    for cid in consumer_ids:
        c = Consumer(cid, assignment[cid], broker, offsets,
                     storage, metrics, args.group,
                     args.consumer_delay, args.commit_every,
                     stop)
        c.start()
        consumers.append(c)

    prod = threading.Thread(target=producer,
                            args=(broker, stop, args.producer_rate),
                            daemon=True)
    prod.start()

    start = time.time()

    try:
        while time.time() - start < args.duration:
            time.sleep(2)
            log.info("[metrics] %s", metrics.snapshot())

    except KeyboardInterrupt:
        log.warning("interruption clavier")

    finally:
        stop.set()
        for c in consumers:
            c.join()
        prod.join()


if __name__ == "__main__":
    main()
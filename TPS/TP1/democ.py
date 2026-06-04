# demo_c_metrics.py
import queue, threading, time, random, uuid

class Metrics:
    def __init__(self):
        self.processed = 0
        self.total_latency = 0.0
        self._lock = threading.Lock()

    def record(self, latency: float):
        with self._lock:
            self.processed += 1
            self.total_latency += latency

    def snapshot(self):
        with self._lock:
            avg_lat = (self.total_latency / self.processed) if self.processed else 0
            return {"processed": self.processed, "avg_latency_ms": round(avg_lat * 1000, 1)}

def monitored_worker(q, metrics, stop):
    while not stop.is_set() or not q.empty():
        try:
            msg = q.get(timeout=1)
        except queue.Empty:
            continue
        time.sleep(random.uniform(0.05, 0.2))  # traitement simulé
        latency = time.time() - msg["created_at"]
        metrics.record(latency)
        q.task_done()

def monitor(q, metrics, stop, interval=2):
    while not stop.is_set():
        snap = metrics.snapshot()
        print(f"[Monitor] backlog={q.qsize():>4}  processed={snap['processed']:>4}  "
              f"avg_latency={snap['avg_latency_ms']:>6.1f}ms")
        time.sleep(interval)

def producer(q, n=20):
    import uuid, random, time
    for _ in range(n):
        msg = {"created_at": time.time(), "id": str(uuid.uuid4())[:8], "value": random.randint(10,50)}
        q.put(msg)
        time.sleep(random.uniform(0.05,0.15))

if __name__ == "__main__":
    q = queue.Queue(maxsize=10)
    metrics = Metrics()
    stop = threading.Event()

    # Producer
    t_prod = threading.Thread(target=producer, args=(q,))
    t_prod.start()

    # Workers
    workers = [threading.Thread(target=monitored_worker, args=(q, metrics, stop), name=f"Worker-{i}") for i in range(2)]
    for w in workers: w.start()

    # Monitor
    t_monitor = threading.Thread(target=monitor, args=(q, metrics, stop))
    t_monitor.start()

    t_prod.join()
    q.join()   # attend que tous les messages soient traités
    stop.set()
    for w in workers: w.join()
    t_monitor.join()

    print("Simulation métriques terminée.")
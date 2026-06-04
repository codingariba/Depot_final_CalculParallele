import time
import threading

from broker.mini_broker import MiniBroker
from service.order_service import OrderService
from producers.event_producer import EventProducer
from consumers.consumer_a import ConsumerA
from consumers.consumer_b import ConsumerB
from dashboard.dashboard import Dashboard

def partition(city):
    return hash(city) % 3

broker = MiniBroker(partitions=3)
producer = EventProducer(broker, partition)
service = OrderService(broker, producer)

ca = ConsumerA(broker, 0)
cb = ConsumerB(broker, 1)

dashboard = Dashboard(ca, cb)
threading.Thread(target=ca.run, daemon=True).start()
threading.Thread(target=cb.run, daemon=True).start()
threading.Thread(target=dashboard.run, daemon=True).start()

orders = [
    {"customer_id": "C1", "city": "Fes", "zone": "Saiss", "courier_id": "CR1", "amount": 245.0, "items_count": 2},
    {"customer_id": "C2", "city": "Casablanca", "zone": "Maarif", "courier_id": "CR2", "amount": 890.5, "items_count": 5},
    {"customer_id": "C3", "city": "Rabat", "zone": "Agdal", "courier_id": "CR3", "amount": 120.0, "items_count": 1},
    {"customer_id": "C4", "city": "Fes", "zone": "Narjiss", "courier_id": "CR1", "amount": 550.0, "items_count": 3},
    {"customer_id": "C5", "city": "Marrakech", "zone": "Guéliz", "courier_id": "CR4", "amount": 175.0, "items_count": 1},
]
for o in orders:
    result = service.create_order(o)
    print("[SERVICE RESPONSE]", result)
    time.sleep(0.5)
while True:
    time.sleep(5)
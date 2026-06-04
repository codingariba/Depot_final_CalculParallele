from datetime import datetime

class EventProducer:
    def __init__(self, broker, partition_fn):
        self.broker = broker
        self.partition_fn = partition_fn

    def publish(self, order, event_type):
        event = {
            "order_id": order["order_id"],
            "city": order["city"],
            "courier_id": order["courier_id"],
            "amount": order["amount"],
            "event_type": event_type,
            "event_time": datetime.utcnow().isoformat()
        }

        partition = self.partition_fn(order["city"])
        offset = self.broker.publish(partition, event)

        print(f"[PRODUCER] {event_type} -> p{partition} offset {offset}")

        return event
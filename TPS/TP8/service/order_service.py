import datetime

class OrderService:
    def __init__(self, broker, producer):
        self.broker = broker
        self.producer = producer
        self.counter = 0

    def create_order(self, data):
        self.counter += 1

        order = dict(data)
        order["order_id"] = f"ORD-{datetime.datetime.now().strftime('%Y%m%d')}-{self.counter:04d}"

        event = self.producer.publish(order, "order_created")

        return {"status": "success", "order_id": order["order_id"]}
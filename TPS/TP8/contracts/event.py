from dataclasses import dataclass, asdict
from datetime import datetime
import json

@dataclass
class OrderEvent:
    order_id: str
    city: str
    event_type: str
    courier_id: str
    amount: float
    event_time: str

    def to_dict(self):
        return asdict(self)

    @staticmethod
    def create(order, event_type):
        return OrderEvent(
            order_id=order.order_id,
            city=order.city,
            event_type=event_type,
            courier_id=order.courier_id,
            amount=order.amount,
            event_time=datetime.utcnow().isoformat()
        )
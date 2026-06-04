from dataclasses import dataclass, asdict
import json

ALLOWED_CITIES = ["Fes", "Casablanca", "Rabat", "Marrakech", "Tanger"]

class ValidationError(Exception):
    pass


@dataclass
class Order:
    customer_id: str
    city: str
    zone: str
    courier_id: str
    amount: float
    items_count: int
    status: str = "created"
    order_id: str = None

    def validate(self):
        if not self.customer_id:
            raise ValidationError("customer_id missing")

        if self.city not in ALLOWED_CITIES:
            raise ValidationError(f"city unknown: {self.city}")

        if self.amount <= 0:
            raise ValidationError("amount must be > 0")

        if self.items_count <= 0:
            raise ValidationError("items_count must be > 0")

    def to_dict(self):
        return asdict(self)
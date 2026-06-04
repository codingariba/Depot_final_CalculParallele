import random

class TemperatureSensor:

    def read(self):
        return round(random.uniform(20, 40), 2)
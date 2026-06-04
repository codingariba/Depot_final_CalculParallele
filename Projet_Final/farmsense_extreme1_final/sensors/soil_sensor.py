import random

class SoilSensor:

    def read(self):
        return round(random.uniform(10, 80), 2)
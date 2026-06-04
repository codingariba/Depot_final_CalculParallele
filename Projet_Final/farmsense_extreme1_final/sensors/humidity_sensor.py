import random

class HumiditySensor:

    def read(self):
        return round(random.uniform(40, 90), 2)
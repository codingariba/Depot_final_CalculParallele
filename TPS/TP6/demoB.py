from dataclasses import dataclass

@dataclass
class SensorState:
    count: int = 0
    sum_temp: float = 0.0

    def update(self, temp: float):
        self.count += 1
        self.sum_temp += temp

    @property
    def avg(self):
        return self.sum_temp / self.count if self.count else 0

states: dict[str, SensorState] = {}

events = [
    ("sensor_A", 22.0), ("sensor_B", 18.5),
    ("sensor_A", 23.5), ("sensor_A", 21.0), ("sensor_B", 19.0),
]

for sensor_id, temp in events:
    if sensor_id not in states:
        states[sensor_id] = SensorState()
    states[sensor_id].update(temp)

for sid, st in states.items():
    print(f"{sid}: avg={st.avg:.1f}°C (n={st.count})")
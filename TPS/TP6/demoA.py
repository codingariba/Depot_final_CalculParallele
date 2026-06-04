from collections import defaultdict
import time

def assign_window(event_time: float, window_size: int = 60) -> int:
    return int(event_time // window_size) * window_size

# Événements simulés (epoch timestamps)
base = int(time.time()) - (int(time.time()) % 60)  # début minute
events = [
    {"sensor": "A", "et": base + 5,  "temp": 22.0},
    {"sensor": "A", "et": base + 25, "temp": 23.0},
    {"sensor": "A", "et": base + 62, "temp": 21.5},  # fenêtre 2
    {"sensor": "A", "et": base + 80, "temp": 24.0},  # fenêtre 2
]

windows = defaultdict(list)
for e in events:
    wk = assign_window(e["et"])
    windows[wk].append(e["temp"])

for wk, temps in sorted(windows.items()):
    avg = sum(temps) / len(temps)
    print(f"Fenêtre {wk}: avg_temp={avg:.1f}°C ({len(temps)} events)")
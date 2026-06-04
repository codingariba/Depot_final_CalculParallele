import time

WINDOW_SIZE = 60
ALLOWED_LATENESS = 120  # secondes

def classify_event(event_time, watermark_current, window_end):
    if event_time >= window_end - WINDOW_SIZE:
        if watermark_current < window_end:
            return "on-time"
    # Fenêtre déjà fermée ?
    lateness = watermark_current - window_end
    if lateness <= ALLOWED_LATENESS:
        return "late-accepted"
    return "too-late-dropped"

# Simulation
base = 1000
watermark = base + 130  # on a déjà vu des events jusqu'à t=1130

# Événement tardif : event_time dans fenêtre [1000, 1060)
result = classify_event(event_time=base + 45, watermark_current=watermark,
                        window_end=base + 60)
print(f"Événement t={base+45}, wm={watermark} → {result}")
# → late-accepted (retard = 130-60 = 70s < 120s)

watermark2 = base + 250
result2 = classify_event(event_time=base + 45, watermark_current=watermark2,
                         window_end=base + 60)
print(f"Événement t={base+45}, wm={watermark2} → {result2}")
# → too-late-dropped (retard = 250-60 = 190s > 120s)

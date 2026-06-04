import json, pathlib

state = {"sensor_A": {"count": 5, "sum": 112.5},
         "sensor_B": {"count": 3, "sum": 57.0}}
watermark = 1700000100.0
checkpoint_path = "checkpoints/state.json"

# --- SAVE ---
pathlib.Path("checkpoints").mkdir(exist_ok=True)
payload = {"watermark": watermark, "state": state}
pathlib.Path(checkpoint_path).write_text(json.dumps(payload, indent=2))
print("Checkpoint sauvegardé.")

# --- Simuler un crash ---
state = {}  # état perdu !
print(f"Après crash : state = {state}")

# --- LOAD ---
data = json.loads(pathlib.Path(checkpoint_path).read_text())
state = data["state"]
watermark = data["watermark"]
print(f"Après reprise : state = {state}")
print(f"Watermark restauré : {watermark}")
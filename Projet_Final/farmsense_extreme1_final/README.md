# 🌱 FarmSense – Smart Farm Dashboard

A real-time IoT farm monitoring dashboard with AI-powered chatbot assistant.

## Features

- **Live sensor dashboard** — Temperature, Humidity, Soil Moisture with trend charts
- **Irrigation decision engine** — Automatically decides when to activate the pump
- **FarmBot AI chatbot** — Ask any question about your farm; Claude reads live sensor data to answer
- **Alert system** — Banners when critical thresholds are breached
- **Beautiful farmer-friendly UI** — Organic earthy design, mobile responsive

## Project Structure

```
project_smartfarm/
├── main.py                    # Entry point (starts server)
├── config.py                  # Thresholds & config
├── requirements.txt
├── dashboard/
│   ├── app.py                 # Flask app + /data + /chat routes
│   ├── templates/index.html   # Main dashboard UI + chatbot
│   └── static/script.js       # Charts, data polling, chat logic
├── sensors/                   # Sensor classes (replace with real hardware)
├── actuators/irrigation.py    # Irrigation decision logic
├── server/                    # TCP socket server for sensor clients
├── database/csv_logger.py     # CSV data logging
├── utils/                     # Logging & alert utilities
├── data/farm_data.csv         # Historical sensor data
└── logs/farm.log
```

## Setup

### 1. Install dependencies
```bash
pip install flask pandas
```

### 2. Configure API key
The `/chat` route in `dashboard/app.py` calls the Anthropic API.
Set your API key as an environment variable:
```bash
export ANTHROPIC_API_KEY=your_key_here
```
Then update `dashboard/app.py` line in the `/chat` route headers to include:
```python
"x-api-key": os.environ.get("ANTHROPIC_API_KEY", ""),
```

### 3. Run the dashboard
```bash
cd dashboard
python app.py
```
Open http://localhost:8000

### 4. (Optional) Run the full system with socket server
```bash
python main.py
```
Then in another terminal:
```bash
python sensors/sensor_client.py
```

## FarmBot Chatbot

FarmBot is powered by Claude (claude-sonnet-4-20250514). It:
- Reads your **live sensor values** on every message
- Knows the current **irrigation status and report**
- Gives practical, actionable farming advice
- Maintains conversation history across turns

Example questions:
- "Should I irrigate right now?"
- "Is my soil moisture OK for tomatoes?"
- "What does 38°C mean for my wheat crop?"
- "Give me a full farm health summary"

## Adding Real Sensors

Replace the `random.uniform(...)` calls in `dashboard/app.py` → `/data` route
with calls to your actual sensor classes:
```python
from sensors.temperature_sensor import TemperatureSensor
temp_sensor = TemperatureSensor()
temp = temp_sensor.read()
```

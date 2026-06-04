from utils.logger import get_logger

logger = get_logger("alerts")

def check_alerts(data):
    alerts = []

    soil = data["soil_moisture"]
    temp = data["temperature"]
    humidity = data["humidity"]

    # --- Soil drought alert ---
    if soil < 20:
        alerts.append("🚨 CRITICAL: Soil extremely dry!")
        logger.warning("Soil critical drought detected")

    elif soil < 30:
        alerts.append("⚠️ Warning: Soil is dry")

    # --- Temperature alert ---
    if temp > 38:
        alerts.append("🔥 Heat alert: Temperature too high!")
        logger.warning("Extreme heat detected")

    # --- Humidity alert ---
    if humidity < 25:
        alerts.append("🌬️ Very dry air detected")

    return alerts
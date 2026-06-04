class IrrigationSystem:

    def control(self, data):
        soil = data["soil_moisture"]
        temp = data["temperature"]
        humidity = data["humidity"]

        report = []

        # --- Soil condition ---
        if soil < 25:
            soil_status = "CRITICALLY DRY"
            report.append("Soil is very dry")
        elif soil < 35:
            soil_status = "DRY"
            report.append("Soil is slightly dry")
        else:
            soil_status = "OK"
            report.append("Soil moisture is normal")

        # --- Temperature condition ---
        if temp > 35:
            temp_status = "VERY HOT"
            report.append("Temperature is too high")
        elif temp > 28:
            temp_status = "WARM"
            report.append("Temperature is warm")
        else:
            temp_status = "NORMAL"
            report.append("Temperature is normal")

        # --- Humidity condition ---
        if humidity < 30:
            humidity_status = "LOW"
            report.append("Air is very dry")
        elif humidity < 50:
            humidity_status = "MEDIUM"
        else:
            humidity_status = "HIGH"

        # --- Decision logic ---
        if soil < 30 and humidity < 50:
            action = "IRRIGATION ON 💧"
            report.append("Irrigation activated due to low soil moisture + low humidity")
        else:
            action = "IRRIGATION OFF ❌"
            report.append("No irrigation needed")

        return {
            "action": action,
            "soil_status": soil_status,
            "temperature_status": temp_status,
            "humidity_status": humidity_status,
            "report": report
        }
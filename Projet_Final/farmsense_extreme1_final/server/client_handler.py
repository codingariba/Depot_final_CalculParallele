import json
from actuators.irrigation import IrrigationSystem
from utils.logger import get_logger
from utils.alerts import check_alerts

logger = get_logger("handler")
irrigation = IrrigationSystem()

def handle_client(conn, addr):
    try:
        data = conn.recv(1024).decode()
        logger.info(f"Raw data received: {data}")

        sensor_data = json.loads(data)

        result = irrigation.control(sensor_data)
        alerts = check_alerts(sensor_data)

        response = {
            **result,
            "alerts": alerts
        }

        logger.info(f"Decision: {result['action']}")

        conn.send(json.dumps(response).encode())

    except Exception as e:
        logger.error(f"Error handling client {addr}: {e}")

    finally:
        conn.close()
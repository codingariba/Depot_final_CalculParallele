import subprocess
import time
from utils.logger import get_logger

logger = get_logger("main")

if __name__ == "__main__":

    logger.info("Starting Smart Farm System")

    server = subprocess.Popen(["python", "server/farm_server.py"])
    time.sleep(2)

    logger.info("System running (server started)")

    try:
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        logger.warning("Stopping system...")
        server.terminate()
        logger.info("System stopped")
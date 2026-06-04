import csv
from datetime import datetime
from config import DATA_FILE

def log_data(data):
    with open(DATA_FILE, "a", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            datetime.now(),
            data["temperature"],
            data["humidity"],
            data["soil_moisture"]
        ])
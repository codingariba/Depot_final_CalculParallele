import socket
import json
import random
import time

HOST = "127.0.0.1"
PORT = 5050

def generate_data():
    return {
        "temperature": random.uniform(15, 40),
        "humidity": random.uniform(30, 90),
        "soil_moisture": random.uniform(10, 80)
    }

while True:
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((HOST, PORT))

    data = json.dumps(generate_data())
    client.send(data.encode())

    response = client.recv(1024).decode()
    print("Server response:", response)

    client.close()
    time.sleep(5)
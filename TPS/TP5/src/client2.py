import socket
import pickle
import time

BROKER_IP = "10.12.64.185"   # ⚠️ ton IP broker
PORT = 5555

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect((BROKER_IP, PORT))

# identification
sock.recv(1024)
sock.send(b"CLIENT")

client_name = "Client-1"  # change en Client-2 sur l'autre PC

for i in range(20):
    msg = {"client": client_name, "id": i, "value": i * 2}
    sock.send(pickle.dumps(msg))
    ack = sock.recv(1024)
    print(f"{client_name} -> Sent {i}, ACK={ack}")
    time.sleep(0.2)

sock.close()
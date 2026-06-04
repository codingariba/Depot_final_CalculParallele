import socket
import pickle

BROKER_IP = "10.12.64.185"
PORT = 5555

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect((BROKER_IP, PORT))

# identification
sock.recv(1024)
sock.send(b"WORKER")

def process(msg):
    print(f"[WORKER] Processed: {msg}")

while True:
    try:
        data = sock.recv(4096)
        if not data:
            break
        msg = pickle.loads(data)
        process(msg)
        sock.send(b"ACK")
    except:
        break

sock.close()
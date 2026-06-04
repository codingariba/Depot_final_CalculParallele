import socket

HOST = "10.12.132.245"  # <-- Remplace par l'IP réelle de server2
PORT_CLIENT2 = 6000

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect((HOST, PORT_CLIENT2))

while True:
    msg = sock.recv(1024).decode()
    if msg:
        print("Server2 dit :", msg)
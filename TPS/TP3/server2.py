import socket, json, signal, sys

# Connexion à server1 (IP réelle du PC où server1 tourne)
HOST_SERVER1 = "10.12.137.177"  # <-- Remplace par l'IP réelle de server1
PORT_SERVER1 = 5001

# Écoute client2
HOST_BIND = "0.0.0.0"
PORT_CLIENT2 = 6000

majorant = None

def signal_handler(sig, frame):
    print("\nArrêt serveur2...")
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)

def trouver_majorant(dico):
    if not dico:
        return None, 0
    max_client = max(dico, key=dico.get)
    return max_client, dico[max_client]

# Connexion à server1
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect((HOST_SERVER1, PORT_SERVER1))
print("Connecté à Server1 pour recevoir moyennes...")

# Socket pour client2
client_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_sock.bind((HOST_BIND, PORT_CLIENT2))
client_sock.listen()
print(f"Serveur2 prêt pour client2 sur port {PORT_CLIENT2}")

conn_client2, addr_client2 = client_sock.accept()
print(f"Client2 connecté : {addr_client2}")

while True:
    data = sock.recv(4096).decode()
    if data:
        dico = json.loads(data)
        majorant, moyenne = trouver_majorant(dico)
        msg = f"Majorant: Client#{majorant} avec moyenne {moyenne}"
        print(msg)
        conn_client2.send(msg.encode())
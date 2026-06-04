import socket, threading, json, signal, sys

# Écoute sur toutes les interfaces
HOST_BIND = "0.0.0.0"
PORT_CLIENT1 = 5000
PORT_SERVER2 = 5001

clients_moyennes = {}
lock = threading.Lock()
server2_conn = None

def signal_handler(sig, frame):
    print("\nArrêt serveur1...")
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)

def valider_note(module, semestre, note):
    if not module.isalpha():
        raise ValueError("Nom du module invalide.")
    if not semestre.upper().startswith("S"):
        raise ValueError("Semestre invalide.")
    try:
        n = float(note)
    except:
        raise ValueError("Note invalide.")
    if n < 0 or n > 20:
        raise ValueError("Note doit être entre 0 et 20.")
    return n

def calculer_moyenne(notes):
    return sum(notes)/len(notes)

def handle_client(conn, addr, client_id):
    print(f"Client1 #{client_id} connecté : {addr}")
    notes = []
    try:
        for i in range(6):
            conn.send(f"Entrez note {i+1} (Module Semestre Note): ".encode())
            data = conn.recv(1024).decode().strip()
            module, semestre, note = data.split()
            n_val = valider_note(module, semestre, note)
            notes.append(n_val)
            conn.send(f"Note acceptée: {module} {semestre} {n_val}".encode())
        moyenne = calculer_moyenne(notes)
        conn.send(f"Moyenne = {moyenne:.2f}".encode())
        with lock:
            clients_moyennes[client_id] = moyenne
            with open("logs.txt","a") as f:
                f.write(f"Client#{client_id} notes={notes} moyenne={moyenne}\n")
        # Envoi au serveur2
        if server2_conn:
            server2_conn.sendall(json.dumps(clients_moyennes).encode())
        print(f"Client#{client_id} moyenne={moyenne}")
    except Exception as e:
        conn.send(f"Erreur: {e}".encode())
    finally:
        conn.close()

def accept_clients():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind((HOST_BIND, PORT_CLIENT1))
    s.listen()
    print(f"Serveur1 en écoute sur port {PORT_CLIENT1}")
    client_id = 0
    while True:
        conn, addr = s.accept()
        client_id += 1
        threading.Thread(target=handle_client, args=(conn, addr, client_id), daemon=True).start()

def accept_server2():
    global server2_conn
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind((HOST_BIND, PORT_SERVER2))
    s.listen()
    print(f"Serveur1 en attente serveur2 sur port {PORT_SERVER2}")
    server2_conn, _ = s.accept()
    print("Serveur2 connecté.")

if __name__ == "__main__":
    threading.Thread(target=accept_server2, daemon=True).start()
    accept_clients()
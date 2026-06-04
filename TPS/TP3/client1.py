import socket

HOST = "10.12.137.177"  # <-- Remplace par l'IP réelle de server1
PORT_CLIENT1 = 5000

def valider_note(module, semestre, note):
    if not module.isalpha(): raise ValueError("Nom module invalide")
    if not semestre.upper().startswith("S"): raise ValueError("Semestre invalide")
    try: n = float(note)
    except: raise ValueError("Note invalide")
    if n<0 or n>20: raise ValueError("Note entre 0 et 20")
    return n

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect((HOST, PORT_CLIENT1))

try:
    for i in range(6):
        prompt = sock.recv(1024).decode()
        while True:
            saisie = input(prompt)
            try:
                module, semestre, note = saisie.split()
                valider_note(module, semestre, note)
                break
            except Exception as e:
                print("Erreur:", e)
        sock.send(saisie.encode())
        print(sock.recv(1024).decode())
    print(sock.recv(1024).decode())
finally:
    sock.close()
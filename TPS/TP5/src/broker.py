import socket
import threading
import queue
import pickle

HOST = "0.0.0.0"
PORT = 5555

main_queue = queue.Queue(maxsize=100)

def handle_client(conn, addr):
    print(f"[CLIENT] connecté {addr}")
    while True:
        try:
            data = conn.recv(4096)
            if not data:
                break
            msg = pickle.loads(data)
            print(f"[BROKER] Reçu: {msg}")
            main_queue.put(msg)
            conn.send(b"ACK")
        except:
            break
    conn.close()
    print(f"[CLIENT] déconnecté {addr}")

def handle_worker(conn, addr):
    print(f"[WORKER] connecté {addr}")
    while True:
        try:
            msg = main_queue.get()
            conn.send(pickle.dumps(msg))
            ack = conn.recv(1024)
            main_queue.task_done()
        except:
            break
    conn.close()
    print(f"[WORKER] déconnecté {addr}")

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind((HOST, PORT))
    sock.listen()
    print(f"[BROKER] Running on {HOST}:{PORT}")

    while True:
        conn, addr = sock.accept()

        # Demande le type
        conn.send(b"TYPE?")
        role = conn.recv(1024).decode()

        if role == "CLIENT":
            threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()
        elif role == "WORKER":
            threading.Thread(target=handle_worker, args=(conn, addr), daemon=True).start()
        else:
            conn.close()

if __name__ == "__main__":
    main()
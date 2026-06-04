import socket
from server.client_handler import handle_client
from utils.logger import get_logger

logger = get_logger("server")

HOST = "0.0.0.0"
PORT = 5050

def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen(10)

    logger.info("Smart Farm Server Started")
    logger.info(f"Listening on {HOST}:{PORT}")
    logger.info("Waiting for sensor connections...")

    while True:
        conn, addr = server.accept()
        logger.info(f"Device connected from {addr}")

        handle_client(conn, addr)

if __name__ == "__main__":
    start_server()
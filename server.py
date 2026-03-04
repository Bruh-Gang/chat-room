import socket
import threading

# picked this randomly
HOST = "localhost"
PORT = 5555

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

clients = []

# threading is confusing man
lock = threading.Lock()


def broadcast(message, sender=None):
    with lock:
        for client in clients:
            if client != sender:
                try:
                    client.send(message.encode())
                except Exception:
                    clients.remove(client)


def handle_client(client_sock, addr):
    print(f"[*] new connection from {addr}")
    with lock:
        clients.append(client_sock)

    broadcast(f"[Server] someone joined from {addr}\n", client_sock)

    while True:
        try:
            message = client_sock.recv(1024).decode()
            if not message:
                break
            print(f"[{addr}]: {message}")
            broadcast(f"[{addr}]: {message}\n", client_sock)
        except Exception as e:
            print(f"error with {addr}: {e}")
            break

    with lock:
        if client_sock in clients:
            clients.remove(client_sock)
    client_sock.close()
    print(f"[-] {addr} disconnected")
    broadcast(f"[Server] {addr} disconnected\n")


def main():
    print(f"[*] server started on {HOST}:{PORT}")
    print("[*] waiting for connections...")

    while True:
        try:
            client_sock, addr = server.accept()
            thread = threading.Thread(target=handle_client, args=(client_sock, addr))
            thread.daemon = True
            thread.start()
        except Exception as e:
            print(f"error: {e}")
            break

    server.close()


if __name__ == "__main__":
    main()

import socket
import threading

# picked this randomly
HOST = "localhost"
PORT = 5555

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

# {socket: username}
clients = {}

# threading is confusing man
lock = threading.Lock()


def broadcast(message, sender_socket=None):
    with lock:
        for client_sock in clients:
            if client_sock != sender_socket:
                try:
                    client_sock.send(message.encode())
                except Exception:
                    pass


def handle_client(client_sock, addr):
    print(f"[*] new connection from {addr}")

    try:
        client_sock.send("Enter username: ".encode())
        username = client_sock.recv(1024).decode().strip()
        if not username:
            username = f"user_{addr[1]}"
    except Exception as e:
        print(f"error getting username: {e}")
        client_sock.close()
        return

    # this might break if two people join at the exact same time idk
    with lock:
        clients[client_sock] = username

    print(f"[+] {username} has joined")
    broadcast(f"[Server] {username} has joined the chat\n", client_sock)
    client_sock.send(f"[Server] welcome {username}! type /help for commands\n".encode())

    while True:
        try:
            message = client_sock.recv(1024).decode().strip()
            if not message:
                break

            if message.startswith("/msg "):
                # /msg username message
                # fragile parsing but works most of the time
                parts = message.split(" ", 2)
                if len(parts) < 3:
                    client_sock.send("[Server] usage: /msg <username> <message>\n".encode())
                    continue
                target_name = parts[1]
                pm_text = parts[2]

                target_sock = None
                with lock:
                    for sock, uname in clients.items():
                        if uname == target_name:
                            target_sock = sock
                            break

                if target_sock is None:
                    client_sock.send(f"[Server] user '{target_name}' not found\n".encode())
                else:
                    try:
                        target_sock.send(f"[PM from {username}]: {pm_text}\n".encode())
                        client_sock.send(f"[PM to {target_name}]: {pm_text}\n".encode())
                    except Exception:
                        client_sock.send(f"[Server] couldn't send message to {target_name}\n".encode())

            elif message == "/list":
                with lock:
                    user_list = list(clients.values())
                names = ", ".join(user_list) if user_list else "nobody"
                client_sock.send(f"[Server] online: {names}\n".encode())

            elif message == "/quit":
                client_sock.send("[Server] bye!\n".encode())
                break

            elif message == "/help":
                help_text = (
                    "[Server] commands:\n"
                    "  /msg <username> <message> - private message\n"
                    "  /list - see who's online\n"
                    "  /quit - disconnect\n"
                    "  /help - show this\n"
                )
                client_sock.send(help_text.encode())

            else:
                broadcast(f"{username}: {message}\n", client_sock)

        except Exception as e:
            print(f"error with {username}: {e}")
            break

    with lock:
        if client_sock in clients:
            del clients[client_sock]
    client_sock.close()
    print(f"[-] {username} has left")
    broadcast(f"[Server] {username} has left the chat\n")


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

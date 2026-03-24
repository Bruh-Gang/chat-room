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

# this lock is supposed to prevent race conditions but idk if i'm using it right
# threading is confusing man
lock = threading.Lock()

# ansi colors for server output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"


def broadcast(message, sender_socket=None):
    # send message to everyone except sender
    with lock:
        dead = []
        for client_sock in clients:
            if client_sock != sender_socket:
                try:
                    client_sock.send(message.encode())
                except Exception:
                    dead.append(client_sock)
        for d in dead:
            remove_client(d)


def broadcast_all(message):
    # send to literally everyone including sender
    with lock:
        dead = []
        for client_sock in clients:
            try:
                client_sock.send(message.encode())
            except Exception:
                dead.append(client_sock)
        for d in dead:
            remove_client(d)


def remove_client(client_sock):
    # dont call this with the lock already held or it deadlocks
    # actually i think i call it inside broadcast sometimes... should fix that
    if client_sock in clients:
        username = clients[client_sock]
        del clients[client_sock]
        try:
            client_sock.close()
        except Exception:
            pass
        return username
    return None


def get_username(sock):
    with lock:
        return clients.get(sock, None)


def handle_client(client_sock, addr):
    print(f"{CYAN}[*] new connection from {addr}{RESET}")

    # get username
    try:
        client_sock.send("Enter username: ".encode())
        username = client_sock.recv(1024).decode().strip()
        if not username:
            username = f"user_{addr[1]}"
    except Exception as e:
        print(f"{RED}[-] error getting username: {e}{RESET}")
        client_sock.close()
        return

    # this might break if two people join at the exact same time idk
    with lock:
        clients[client_sock] = username

    print(f"{GREEN}[+] {username} has joined{RESET}")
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
            print(f"{RED}[-] error with {username}: {e}{RESET}")
            break

    # cleanup
    with lock:
        if client_sock in clients:
            del clients[client_sock]
    try:
        client_sock.close()
    except Exception:
        pass

    print(f"{RED}[-] {username} has left{RESET}")
    broadcast(f"[Server] {username} has left the chat\n")


def kick_user(target_name):
    target_sock = None
    with lock:
        for sock, uname in clients.items():
            if uname == target_name:
                target_sock = sock
                break

    if target_sock is None:
        print(f"{YELLOW}[!] user '{target_name}' not found{RESET}")
        return

    try:
        target_sock.send("[Server] you have been kicked\n".encode())
        target_sock.close()
    except Exception:
        pass

    with lock:
        if target_sock in clients:
            del clients[target_sock]

    print(f"{YELLOW}[!] kicked {target_name}{RESET}")
    broadcast(f"[Server] {target_name} was kicked\n")


def server_announce(msg):
    broadcast_all(f"[ANNOUNCEMENT] {msg}\n")
    print(f"{CYAN}[>] announced: {msg}{RESET}")


def admin_console():
    # server admin commands - only works from this terminal
    while True:
        try:
            cmd = input()
            if cmd.startswith("kick "):
                target = cmd[5:].strip()
                kick_user(target)
            elif cmd.startswith("announce "):
                msg = cmd[9:].strip()
                server_announce(msg)
            else:
                print(f"{YELLOW}[!] unknown command. try: kick <user> | announce <msg>{RESET}")
        except Exception as e:
            print(f"{RED}[-] admin console error: {e}{RESET}")
            break


def main():
    print(f"{GREEN}[*] server started on {HOST}:{PORT}{RESET}")
    print(f"{CYAN}[*] waiting for connections...{RESET}")

    # admin console in background thread
    admin_thread = threading.Thread(target=admin_console, daemon=True)
    admin_thread.start()

    while True:
        try:
            client_sock, addr = server.accept()
            thread = threading.Thread(target=handle_client, args=(client_sock, addr))
            thread.daemon = True
            thread.start()
        except Exception as e:
            print(f"{RED}[-] accept error: {e}{RESET}")
            break

    server.close()


if __name__ == "__main__":
    main()

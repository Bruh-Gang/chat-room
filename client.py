import socket
import threading
import sys

# change this to your ip if you want friends to connect
HOST = "localhost"
PORT = 5555  # picked this randomly (same as server)

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
username = ""


def receive_messages():
    while True:
        try:
            message = client.recv(1024).decode()
            if not message:
                print("\n[disconnected from server]")
                break
            print(message, end="", flush=True)
        except Exception as e:
            print(f"\n[error: {e}]")
            break
    client.close()
    sys.exit(0)


def main():
    global username

    try:
        client.connect((HOST, PORT))
    except Exception as e:
        print(f"[!] couldn't connect to {HOST}:{PORT} - {e}")
        print("[!] make sure the server is running")
        sys.exit(1)

    print(f"[*] connected to {HOST}:{PORT}")

    try:
        prompt = client.recv(1024).decode()
        print(prompt, end="", flush=True)
        username = input()
        client.send(username.encode())
    except Exception as e:
        print(f"[!] error during login: {e}")
        client.close()
        sys.exit(1)

    recv_thread = threading.Thread(target=receive_messages)
    recv_thread.daemon = True
    recv_thread.start()

    while True:
        try:
            message = input()
            if message.strip() == "":
                continue
            client.send(message.encode())
            if message.strip() == "/quit":
                break
        except KeyboardInterrupt:
            try:
                client.send("/quit".encode())
            except Exception:
                pass
            client.close()
            break
        except Exception as e:
            print(f"[error: {e}]")
            break


if __name__ == "__main__":
    main()

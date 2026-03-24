import socket
import threading
import sys

# change this to your ip if you want friends to connect
HOST = "localhost"
PORT = 5555  # picked this randomly (same as server)

# should probably add ssl or something but whatever
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

username = ""


def receive_messages():
    while True:
        try:
            message = client.recv(1024).decode()
            if not message:
                print("\n[disconnected from server]")
                break
            # print without adding extra newline since server already adds one
            print(message, end="", flush=True)
        except Exception as e:
            print(f"\n[error receiving message: {e}]")
            break

    client.close()
    sys.exit(0)


def send_messages():
    while True:
        try:
            message = input()
            if message.strip() == "":
                continue
            client.send(message.encode())
            if message.strip() == "/quit":
                break
        except Exception as e:
            print(f"[error sending: {e}]")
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

    # server asks for username first
    try:
        prompt = client.recv(1024).decode()
        print(prompt, end="", flush=True)
        username = input()
        client.send(username.encode())
    except Exception as e:
        print(f"[!] error during login: {e}")
        client.close()
        sys.exit(1)

    # two threads - one for receiving, one for sending
    recv_thread = threading.Thread(target=receive_messages)
    recv_thread.daemon = True
    recv_thread.start()

    send_thread = threading.Thread(target=send_messages)
    send_thread.daemon = True
    send_thread.start()

    # keep main thread alive
    try:
        recv_thread.join()
        send_thread.join()
    except KeyboardInterrupt:
        print("\n[*] ctrl+c detected, disconnecting...")
        try:
            client.send("/quit".encode())
        except Exception:
            pass
        client.close()
        sys.exit(0)


if __name__ == "__main__":
    main()

import socket
import threading
import sys

# change this to your ip if you want friends to connect
HOST = "localhost"
PORT = 5555

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)


def receive_messages():
    while True:
        try:
            message = client.recv(1024).decode()
            if not message:
                print("\n[disconnected]")
                break
            print(message, end="", flush=True)
        except Exception as e:
            print(f"\n[error: {e}]")
            break
    sys.exit(0)


def main():
    try:
        client.connect((HOST, PORT))
    except Exception as e:
        print(f"[!] couldn't connect: {e}")
        sys.exit(1)

    print(f"[*] connected to {HOST}:{PORT}")

    recv_thread = threading.Thread(target=receive_messages)
    recv_thread.daemon = True
    recv_thread.start()

    while True:
        try:
            message = input()
            client.send(message.encode())
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"[error: {e}]")
            break

    client.close()


if __name__ == "__main__":
    main()

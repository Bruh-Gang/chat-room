import socket

# picked this randomly
HOST = "localhost"
PORT = 5555

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(1)

print(f"[*] server started on {HOST}:{PORT}")
print("[*] waiting for connection...")

client_sock, addr = server.accept()
print(f"[*] got connection from {addr}")

while True:
    try:
        message = client_sock.recv(1024).decode()
        if not message:
            break
        print(f"received: {message}")
        client_sock.send(f"got your message: {message}".encode())
    except Exception as e:
        print(f"error: {e}")
        break

client_sock.close()
server.close()
print("[*] done")

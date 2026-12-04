#!/usr/bin/env python3
import socket
import sys
import threading

BUFFER_SIZE = 4096
ENCODING = "utf-8"
EXIT_COMMAND = "FIN"
DEFAULT_PORT = 9999

hostname = socket.gethostname()

if len(sys.argv) < 2:
    server_ip = socket.gethostbyname(hostname)
else:
    server_ip = sys.argv[1]

if len(sys.argv) < 3:
    port = DEFAULT_PORT
else:
    port = int(sys.argv[2])

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

def receive_messages():
    while True:
        try:
            message = client.recv(BUFFER_SIZE).decode(ENCODING)
        except OSError:
            break

        if message == "":
            print("Connection closed by the server")
            break
        print(message)

def main():
    client.connect((server_ip, port))

    alias = ""
    while alias == "":
        alias = input("Your alias: ").strip()
    client.send(alias.encode(ENCODING))

    receiver = threading.Thread(group=None, target=receive_messages, name=None, args=(), kwargs={}, daemon=True)
    receiver.start()

    print("Type " + EXIT_COMMAND + " to leave the chat.")
    message = ""
    try:
        while message.upper() != EXIT_COMMAND:
            message = input()
            if message == "":
                continue
            client.send(message.encode(ENCODING))
    except KeyboardInterrupt:
        client.send(EXIT_COMMAND.encode(ENCODING))
    except OSError:
        pass

    client.close()
    print("Disconnected")

if __name__ == "__main__":
    main()
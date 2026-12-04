#!/usr/bin/env python3
import socket
import sys
import threading
import signal

BUFFER_SIZE = 4096
ENCODING = "utf-8"
EXIT_COMMAND = "FIN"
DEFAULT_PORT = 9999
DEFAULT_LOG_FILE = "/var/log/chat/chat.log"

client_threads = []
clients = []
aliases = []

if len(sys.argv) < 2:
    port = DEFAULT_PORT
else:
    port = int(sys.argv[1])

if len(sys.argv) > 2:
    log_file = sys.argv[2]
else:
    log_file = DEFAULT_LOG_FILE

hostname = socket.gethostname()
ip_address = socket.gethostbyname(hostname)

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

def write_log(text):
    print(text)
    with open(log_file, "a", encoding=ENCODING) as file:
        file.write(text + "\n")

def broadcast(message):
    for client in clients:
        client.send(message.encode(ENCODING))

def handle_client(client, client_info):
    client_ip = client_info[0]
    client_port = str(client_info[1])
    alias = client.recv(BUFFER_SIZE).decode(ENCODING)

    if alias in aliases:
        client.send("Alias already in use, connection closed".encode(ENCODING))
        client.close()
        return

    clients.append(client)
    aliases.append(alias)

    write_log("Connection from " + alias + " (" + client_ip + ":" + client_port + ")")
    broadcast(alias + " joined the chat")
    message = ""

    while True:
        if message.upper() != EXIT_COMMAND:
            message = client.recv(BUFFER_SIZE).decode(ENCODING)

            if message == "":
                message = EXIT_COMMAND
            if message.upper() != EXIT_COMMAND:
                write_log("Message from " + alias + " (" + client_ip + ":" + client_port + "): " + message)
                broadcast(alias + ": " + message)
        else:
            clients.remove(client)
            aliases.remove(alias)
            client.close()
            write_log("Connection closed with " + alias + " (" + client_ip + ":" + client_port + ")")
            broadcast(alias + " left the chat")
            break

def stop_server(signum, frame):
    write_log("Server shutting down")
    for client in clients:
        client.close()

    server.close()
    sys.exit(0)

def main():
    server.bind((ip_address, port))
    server.listen(5)

    signal.signal(signal.SIGINT, stop_server)
    signal.signal(signal.SIGTERM, stop_server)

    write_log("Chat server started, listening on " + ip_address + ":" + str(port))
    while True:
        client, client_info = server.accept()
        client_threads.append(threading.Thread(group=None, target=handle_client, name=None, args=(client, client_info), kwargs={}, daemon=True))
        client_threads[-1].start()

if __name__ == "__main__":
    main()
# Python Chat Server in a Docker Container

**Course:** UE 5-3 Networking – HELB
**Student:** costawaldyr
**Docker Hub image:** [costawaldyr/chat-server](https://hub.docker.com/r/costawaldyr/chat-server)
**Source code:** [github.com/Costawaldyr/chat-server-docker](https://github.com/Costawaldyr/HELB-chat-server-docker)

---

## 1. Goal

Build a Docker image based on **Alpine** that starts the Python chat server
created in the previous assignment.

- Server logs are stored in a **named volume** (`/var/log/chat`).
- The image is published on **Docker Hub**.

## 2. Project contents

| File | Role |
|---|---|
| `Dockerfile` | Instructions to build the image |
| `.dockerignore` | Files excluded from the image build |
| `server.py` | Multi-client chat server (threads), copied into the image |
| `client.py` | Chat client, run on the user's machine |
| `README.md` | This documentation |

## 3. How the chat works

**Server (`server.py`)**
- Listens over TCP on port 9999 by default.
- Starts one thread per connected client (`handle_client`).
- The first message sent by a client is its **alias**, which must be unique.
- Every message received is forwarded to **all** connected clients (`send_msg`).
- Everything printed to the console is also written to the log file (`write_log`).
- Shuts down cleanly with `Ctrl-C` (SIGINT) or `docker stop` (SIGTERM).

Usage: `python3 server.py [port] [log_file]`

| Argument | Default |
|---|---|
| Port | `9999` |
| Log file | `/var/log/chat/chat.log` |

**Client (`client.py`)**
- Connects to the server using the IP address and port given as arguments.
- A thread (`receive_msg`) displays messages from other clients while the user is typing.
- Sending `FIN` closes the connection.

Usage: `python3 client.py [server_ip] [port]`

## 4. The Dockerfile

```dockerfile
FROM alpine:3.22

LABEL maintainer="costawaldyr" description="Serveur de chat Python - UE 5-3 Réseaux HELB"

ENV PYTHONUNBUFFERED=1

RUN apk add --no-cache python3 \
    && adduser -D -H chat \
    && mkdir -p /var/log/chat \
    && chown chat:chat /var/log/chat

WORKDIR /app

COPY --chown=chat:chat server.py .

USER chat

EXPOSE 9999/tcp

VOLUME /var/log/chat

ENTRYPOINT ["python3", "server.py"]
CMD ["9999", "/var/log/chat/chat.log"]
```

| Instruction | Explanation |
|---|---|
| `FROM alpine:3.22` | Lightweight Alpine base image, with a pinned version |
| `LABEL` | Metadata: author and description |
| `ENV PYTHONUNBUFFERED=1` | Server output appears immediately in `docker logs` |
| `RUN apk add --no-cache` | Installs Python without keeping the package cache, for a smaller image |
| `adduser -D -H chat` | Creates a user with no password and no home directory: the server does not run as root |
| `mkdir` + `chown` | Creates the log directory and gives ownership to the `chat` user |
| `WORKDIR /app` | Working directory inside the container |
| `COPY --chown` | Copies only the server script |
| `USER chat` | Runs the server without root privileges |
| `EXPOSE 9999/tcp` | Documents the port used by the server |
| `VOLUME /var/log/chat` | Log directory, mounted as a named volume |
| `ENTRYPOINT` | Program started when the container starts |
| `CMD` | Default arguments (port and log file), can be overridden at run time |

The `RUN` commands are chained with `&&` to create a single layer.
The `.dockerignore` file keeps unnecessary files (client, documentation) out of the image.

## 5. Build steps and commands used

```bash
# 1. Build the image
docker build -t costawaldyr/chat-server:1.0 .

# 2. Check that the image exists
docker images

# 3. Local test
docker volume create chat-logs
docker run -d --name chat -p 9999:9999 -v chat-logs:/var/log/chat costawaldyr/chat-server:1.0
docker logs chat
python3 client.py 127.0.0.1 9999
docker exec chat cat /var/log/chat/chat.log

# 4. Publish to Docker Hub (multi-platform: Intel/AMD and Apple Silicon)
docker login
docker buildx build --platform linux/amd64,linux/arm64 -t costawaldyr/chat-server:1.0 -t costawaldyr/chat-server:latest --push .
```

---

## 6. Installation and testing (for the teacher)

### Requirements
- **Docker** (Docker Desktop on Windows / macOS, or Docker Engine on Linux)
- **Python 3** to run the client (no external modules needed)

### Step 1 – Pull the image
```bash
docker pull costawaldyr/chat-server:1.0
```

### Step 2 – Create the named volume for the logs
```bash
docker volume create chat-logs
```

### Step 3 – Start the server
```bash
docker run -d --name chat -p 9999:9999 -v chat-logs:/var/log/chat costawaldyr/chat-server:1.0
```
- `-d`: runs the container in the background
- `-p 9999:9999`: forwards port 9999 of the host to the container
- `-v chat-logs:/var/log/chat`: mounts the log volume

Check that the server is running:
```bash
docker ps
docker logs chat
```

### Step 4 – Start the clients
Open **2 or 3 terminals** in the project folder:
```bash
python3 client.py 127.0.0.1 9999
```
On Windows: `python client.py 127.0.0.1 9999`

1. Enter an alias (for example `Alice`, then `Bob` in another terminal).
2. Type messages: they appear for all connected clients.
3. Type `FIN` to quit.

### Step 5 – Test scenarios

The chat messages are displayed in French.

| Test | Expected result |
|---|---|
| Two clients send messages | Each message appears for all clients |
| A client connects | The others see « … a rejoint le chat » (… joined the chat) |
| A second client uses an alias already taken | « Alias déjà utilisé, connexion fermée » (alias already in use, connection closed) |
| A client types `FIN` | The others see « … a quitté le chat » (… left the chat) |
| `docker stop chat` | Clients display « Connexion fermée par le serveur » (connection closed by the server) |

### Step 6 – Read the logs
```bash
# While the container is running
docker exec chat cat /var/log/chat/chat.log

# From the volume, even if the container is stopped
docker run --rm -v chat-logs:/data alpine cat /data/chat.log

# Volume information
docker volume inspect chat-logs
```

**Proof that the logs persist:** remove the container, create a new one with the
same volume, then read the logs again.
```bash
docker rm -f chat
docker run -d --name chat -p 9999:9999 -v chat-logs:/var/log/chat costawaldyr/chat-server:1.0
docker exec chat cat /var/log/chat/chat.log
```
The previous lines are still there, because they are stored in the volume, not in the container.

### Option – Change the port
Values written after the image name override the Dockerfile `CMD`:
```bash
docker run -d --name chat -p 8888:8888 -v chat-logs:/var/log/chat costawaldyr/chat-server:1.0 8888 /var/log/chat/chat.log
python3 client.py 127.0.0.1 8888
```

### Step 7 – Clean up
```bash
docker stop chat
docker rm chat
docker volume rm chat-logs
docker rmi costawaldyr/chat-server:1.0
```

## 7. Troubleshooting

| Problem | Solution |
|---|---|
| `port is already allocated` | Port 9999 is already in use: choose another port (see "Change the port") |
| `Connection refused` on the client | Check that the container is running with `docker ps` and use the IP

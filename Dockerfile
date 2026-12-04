FROM alpine:3.22

LABEL maintainer="costawaldyr" description="Multi-client Python chat server - UE 5-3 Networking HELB"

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
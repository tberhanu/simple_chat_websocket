import socket
import threading
import time
from db import DB

HOST = '127.0.0.1'
PORT = 5001

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

clients = []
nicknames = []

# initialize DB (file `chat.db` in project dir)
db = DB('chat.db')


def broadcast(message: bytes):
    for client in clients:
        try:
            client.send(message)
        except:
            # ignore send errors here; client cleanup handled elsewhere
            pass


def handle_client(client):
    while True:
        try:
            message = client.recv(1024)
            if not message:
                raise ConnectionError()
            # try to decode and persist chat messages of form 'sender: content'
            try:
                text = message.decode('utf-8')
            except Exception:
                text = ''
            if ': ' in text:
                sender, content = text.split(': ', 1)
                try:
                    db.save_message(sender, content, time.time())
                except Exception:
                    # swallow DB errors to avoid crashing server
                    pass
            broadcast(message)
        except Exception:
            if client in clients:
                index = clients.index(client)
                clients.remove(client)
                client.close()
                try:
                    nickname = nicknames[index]
                    broadcast(f"{nickname} left the chat.".encode('utf-8'))
                    nicknames.remove(nickname)
                except Exception:
                    pass
            break


def receive():
    print("Server is running...")
    while True:
        client, address = server.accept()
        print(f"Connected with {address}")

        client.send("NICK".encode('utf-8'))
        nickname = client.recv(1024).decode('utf-8')

        nicknames.append(nickname)
        clients.append(client)

        print(f"Nickname is {nickname}")
        broadcast(f"{nickname} joined the chat!".encode('utf-8'))
        client.send("Connected to server.".encode('utf-8'))

        # send recent history to newly connected client
        try:
            msgs = db.get_messages(limit=50)
            for m in msgs:
                formatted = f"{m['sender']}: {m['content']}"
                try:
                    client.send(formatted.encode('utf-8'))
                except Exception:
                    pass
        except Exception:
            pass

        thread = threading.Thread(target=handle_client, args=(client,))
        thread.start()


if __name__ == '__main__':
    try:
        receive()
    finally:
        db.close()


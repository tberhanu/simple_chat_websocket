import socket
import threading
import sys

nickname = input("Choose your nickname: ")

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(('127.0.0.1', 5001))

# local history of received messages
history = []


def receive():
    while True:
        try:
            data = client.recv(4096)
            if not data:
                print("Disconnected from server.")
                client.close()
                break
            message = data.decode('utf-8')
            if message == "NICK":
                client.send(nickname.encode('utf-8'))
            else:
                print(message)
                history.append(message)
        except Exception:
            print("An error occurred in receive thread.")
            try:
                client.close()
            except Exception:
                pass
            break


def write():
    try:
        while True:
            text = input('')
            if not text:
                continue
            # local commands start with '/'
            if text.startswith('/'):
                if text.startswith('/history'):
                    parts = text.split()
                    try:
                        n = int(parts[1]) if len(parts) > 1 else 50
                    except Exception:
                        n = 50
                    to_show = history[-n:]
                    print(f"--- History (last {len(to_show)} messages) ---")
                    for line in to_show:
                        print(line)
                    print("--- End History ---")
                elif text.startswith('/quit') or text.startswith('/exit'):
                    print('Exiting...')
                    try:
                        client.close()
                    except Exception:
                        pass
                    break
                else:
                    print("Unknown command. Use /history [n] or /quit")
                continue

            message = f"{nickname}: {text}"
            try:
                client.send(message.encode('utf-8'))
            except Exception:
                print('Failed to send message.')
    except KeyboardInterrupt:
        try:
            client.close()
        except Exception:
            pass


receive_thread = threading.Thread(target=receive, daemon=True)
receive_thread.start()

write_thread = threading.Thread(target=write, daemon=True)
write_thread.start()

try:
    # wait while threads run; join with timeout so KeyboardInterrupt is handled
    while receive_thread.is_alive() and write_thread.is_alive():
        receive_thread.join(0.5)
except KeyboardInterrupt:
    try:
        client.close()
    except Exception:
        pass

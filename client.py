"""
Its'Me
"""

# UDP Chat Client (chat_client.py)

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Random.random import randint
import base64
import socket
import sys
import threading
import hashlib

SESSION_KEY = None  

# Diffie-Hellman parameters for key exchange
DH_PRIME = 0xE487EBE3 # A large prime number
DH_GENERATOR = 2  # A primitive root modul

# Padding function for AES encryption
def pad(s):
    return s + (16 - len(s) % 16) * chr(16 - len(s) % 16)
def unpad(s):
    return s[:-ord(s[len(s)-1:])]

# AES encryption and decryption functions
def encrypt_message(key, plaintext):
    iv = get_random_bytes(16)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ct_bytes = cipher.encrypt(pad(plaintext).encode('utf-8'))
    return base64.b64encode(iv + ct_bytes).decode('utf-8')

def decrypt_message(key, ciphertext):
    raw = base64.b64decode(ciphertext)
    iv = raw[:16]
    ct = raw[16:]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    pt = unpad(cipher.decrypt(ct).decode('utf-8'))
    return pt

# Diffie-Hellman key exchange function
def diffie_hellman_exchange(sock, server_address):
    # 1. Client generates DH key pair
    private = randint(2, DH_PRIME - 2)
    public = pow(DH_GENERATOR, private, DH_PRIME)
    # 2. Send public key to server
    sock.sendto(f"DH_PUBLIC:{public}".encode(), server_address)
    # 3. Receive server's public key
    data, _ = sock.recvfrom(1024)
    if data.startswith(b"DH_PUBLIC:"):
        server_public = int(data.decode().split(":")[1])
        # 4. Compute shared secret
        shared_secret = pow(server_public, private, DH_PRIME)
        # 5. Use first 16 bytes of SHA-256 hash as AES key
        key = hashlib.sha256(str(shared_secret).encode()).digest()[:16]
        print("[CLIENT] DH key exchange successful. Secure session key established.")
        return key
    else:
        raise Exception("DH exchange failed.")

class ChatClient:
    def __init__(self, server_ip, server_port):
        self.server_address = (server_ip, server_port)
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        global SESSION_KEY
        SESSION_KEY = diffie_hellman_exchange(self.sock, self.server_address)

    def send_greeting(self):
        self.sock.sendto("GREETING".encode('utf-8'), self.server_address)

    def send_message(self, text):
        """Send a message to the server."""
        self.sock.sendto(text.encode('utf-8'), self.server_address)

    def receive_messages(self):
        while True:
            try:
                data, _ = self.sock.recvfrom(1024)
                print(data.decode('utf-8'))
            except:
                continue

    def run(self):
        receiver_thread = threading.Thread(target=self.receive_messages, daemon=True)
        receiver_thread.start()

        print("[CLIENT] Connected to server. Type your messages below:")
        self.send_greeting()
        while True:
            try:
                msg = input()
                if msg.strip() != "":
                    if msg.startswith("SECURE_SIGNUP:"):
                        try:
                            _, credentials = msg.split("SECURE_SIGNUP:", 1)
                            username, password = credentials.split(":")
                            self.secure_signup(username.strip(), password.strip())
                            print("[CLIENT] Secure signup request sent.")
                        except Exception:
                            print("[CLIENT] Format: SECURE_SIGNUP:username:password")
                    elif msg.startswith("SECURE_SIGNIN:"):
                        try:
                            _, credentials = msg.split("SECURE_SIGNIN:", 1)
                            username, password = credentials.split(":")
                            self.secure_signin(username.strip(), password.strip())
                            print("[CLIENT] Secure signin request sent.")
                        except Exception:
                            print("[CLIENT] Format: SECURE_SIGNIN:username:password")
                    elif msg.startswith("SECURE_MESSAGE:"):
                        try:
                            _, rest = msg.split("SECURE_MESSAGE:", 1)
                            username, message = rest.split(":", 1)
                            payload = f"{username.strip()}:{message.strip()}"
                            encrypted = encrypt_message(SESSION_KEY, payload)
                            self.sock.sendto(f"SECURE_MESSAGE:{encrypted}".encode('utf-8'), self.server_address)
                            print("[CLIENT] Secure message sent to user:", username.strip())
                        except Exception:
                            print("[CLIENT] Format: SECURE_MESSAGE:username:message")
                    elif msg.startswith("BROADCAST:"):
                        try:
                            _, message = msg.split("BROADCAST:", 1)
                            encrypted = encrypt_message(SESSION_KEY, message.strip())
                            self.sock.sendto(f"BROADCAST:{encrypted}".encode('utf-8'), self.server_address)
                            print("[CLIENT] Broadcast message sent.")
                        except Exception:
                            print("[CLIENT] Format: BROADCAST:message")
                    else:
                        self.send_message(msg)
            except KeyboardInterrupt:
                print("\n[CLIENT] Exiting chat.")
                self.send_message("q!")
                break

    def secure_signup(self, username, password):
        payload = f"{username}:{password}"
        encrypted = encrypt_message(SESSION_KEY, payload)
        self.sock.sendto(f"SECURE_SIGNUP:{encrypted}".encode('utf-8'), self.server_address)

    def secure_signin(self, username, password):
        payload = f"{username}:{password}"
        encrypted = encrypt_message(SESSION_KEY, payload)
        self.sock.sendto(f"SECURE_SIGNIN:{encrypted}".encode('utf-8'), self.server_address)

    def send_secure_message(self, text):
        encrypted = encrypt_message(SESSION_KEY, text)
        self.sock.sendto(f"SECURE_MESSAGE:{encrypted}".encode('utf-8'), self.server_address)

if __name__ == "__main__":
    # By default use localhost and port 12345
    server_ip = "127.0.0.1"  # ip address of the server
    server_port = 12345      # default port

    print(f"[CLIENT] Connecting to server at {server_ip}:{server_port}...")
    client = ChatClient(server_ip, server_port)
    client.run()

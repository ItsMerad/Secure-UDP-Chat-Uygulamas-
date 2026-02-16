"""
Its'Me
"""

# UDP Chat Server (chat_server.py)

import socket
import sys
import json
import hashlib
import os 
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes
import base64
from Crypto.Random.random import randint

SESSION_KEY = None 

# Diffie-Hellman parametreleri (küçük değerler örnek için, gerçekte büyük asal ve jeneratör kullanılmalı)
DH_PRIME = 0xE487EBE3  # Örnek asal sayı (küçük, test için)
DH_GENERATOR = 2

SESSION_KEYS = {}  # client_address -> session_key

def diffie_hellman_exchange(sock, client_address, client_public):
    private = randint(2, DH_PRIME - 2)
    public = pow(DH_GENERATOR, private, DH_PRIME)
    # Sunucu kendi public anahtarını gönderir
    sock.sendto(f"DH_PUBLIC:{public}".encode(), client_address)
    # Ortak anahtarı hesapla
    shared_secret = pow(client_public, private, DH_PRIME)
    import hashlib
    key = hashlib.sha256(str(shared_secret).encode()).digest()[:16]
    return key

class ChatServer:
    def __init__(self, port):
        self.clients = {}  # Authenticated clients (client_address -> username)
        self.client_ports = {}  # Client-specific ports (username -> port)
        self.credentials = {}  # Stored user credentials (username -> {"salt": ..., "hashed_password": ...})
        self.pending_clients = {}  # Clients in the process of signing in or signing up
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(("", port))
        print(f"[SERVER] Chat server is running on port {port} and IP 192.168.1.6 (UDP).")

        # Load user credentials when server starts
        try:
            with open("credentials.json", "r") as f:
                self.credentials = json.load(f)
                print(f"[INFO] Loaded {len(self.credentials)} user(s) from credentials.json.")
        except FileNotFoundError:
            print("[INFO] No credentials file found. Starting with an empty credentials list.")

    def hash_password(self, password, salt=None):
        """Hash a password securely using SHA-256 with a salt."""
        if salt is None:
            salt = os.urandom(16).hex()  # Rastgele bir salt oluştur
        salted_password = (salt + password).encode()
        hashed_password = hashlib.sha256(salted_password).hexdigest()
        return salt, hashed_password

    def verify_password(self, password, salt, hashed_password):
        """Verify a password against its hashed version."""
        salted_password = (salt + password).encode()
        new_hashed_password = hashlib.sha256(salted_password).hexdigest()
        return new_hashed_password == hashed_password

    def assign_port(self, username):
        """Assign a unique port to a user."""
        base_port = 20000  # Dinamik portlar için başlangıç portu
        assigned_port = base_port + len(self.client_ports) + 1
        self.client_ports[username] = assigned_port
        return assigned_port

    def run(self):
        while True:
            try:
                data, client_address = self.sock.recvfrom(1024)
                message = data.decode().strip()
                # DH key exchange
                if message.startswith("DH_PUBLIC:"):
                    client_public = int(message.split(":")[1])
                    key = diffie_hellman_exchange(self.sock, client_address, client_public)
                    SESSION_KEYS[client_address] = key
                    print(f"[DH] Key exchange successful: {client_address}")
                    continue

                if client_address not in self.clients and client_address not in self.pending_clients:
                    # New connection
                    print(f"[INFO] New connection from {client_address}.")
                    self.sock.sendto("Welcome! Please send SECURE_SIGNUP:<username>:<password> or SECURE_SIGNIN:<username>:<password>".encode('utf-8'), client_address)
                    self.pending_clients[client_address] = {"stage": "choice"}
                elif client_address in self.clients:
                    # Only authenticated clients can send messages
                    self.handle_authenticated_message(message, client_address)
                else:
                    # Clients in authentication process
                    self.handle_client_message(message, client_address)

            except Exception as e:
                print(f"[ERROR] {e}")
                continue

    def handle_client_message(self, message, client_address):
        """Handle only secure signup and signin messages."""
        key = SESSION_KEYS.get(client_address)
        if not key:
            self.sock.sendto("ERROR: DH key exchange not completed.".encode('utf-8'), client_address)
            return
        if message.startswith("SECURE_SIGNUP:"):
            encrypted_blob = message[len("SECURE_SIGNUP:"):]
            try:
                payload = decrypt_message(key, encrypted_blob)
                username, password = payload.split(":")
                self.handle_signup(f"SECURE_SIGNUP:{username}:{password}", client_address)
            except Exception as e:
                self.sock.sendto("SIGNUP_FAIL: Decryption error.".encode('utf-8'), client_address)
        elif message.startswith("SECURE_SIGNIN:"):
            encrypted_blob = message[len("SECURE_SIGNIN:"):]
            try:
                payload = decrypt_message(key, encrypted_blob)
                username, password = payload.split(":")
                self.handle_signin(f"SECURE_SIGNIN:{username}:{password}", client_address)
            except Exception as e:
                self.sock.sendto("SIGNIN_FAIL: Decryption error.".encode('utf-8'), client_address)
        else:
            # All other messages are rejected
            print(f"[WARNING] Unauthorized message from {client_address}: {message}")
            self.sock.sendto("ERROR: Only SECURE_SIGNUP or SECURE_SIGNIN allowed.".encode('utf-8'), client_address)

    def handle_authenticated_message(self, message, client_address):
        """Handle messages from authenticated clients."""
        key = SESSION_KEYS.get(client_address)
        username = self.clients.get(client_address)
        if not username:
            print(f"[WARNING] Unauthenticated client tried to send a message from {client_address}")
            return

        if message.startswith("GREETING"):
            print(f"[INFO] Authenticated client '{username}' sent GREETING from {client_address}")
            self.sock.sendto("GREETING_OK: Hello!".encode('utf-8'), client_address)
        elif message.startswith("SECURE_MESSAGE:"):
            encrypted_blob = message[len("SECURE_MESSAGE:"):]
            try:
                payload = decrypt_message(key, encrypted_blob)
                target_username, msg = payload.split(":", 1)
                target_addr = self.get_client_address_by_username(target_username.strip())
                if target_addr:
                    direct_message = f"[DM] {username} -> {target_username}: {msg}"
                    self.sock.sendto(direct_message.encode('utf-8'), target_addr)
                    print(f"[DM] {username} -> {target_username}: {msg}")
                else:
                    self.sock.sendto(f"USER_NOT_FOUND: {target_username}".encode('utf-8'), client_address)
            except Exception as e:
                self.sock.sendto("SECURE_MESSAGE_FAIL: Decryption error.".encode('utf-8'), client_address)
        elif message.startswith("BROADCAST:"):
            encrypted_blob = message[len("BROADCAST:"):]

            try:
                msg = decrypt_message(key, encrypted_blob)
                broadcast_message = f"[BROADCAST] {username}: {msg}"
                print(broadcast_message)
                for client, user in self.clients.items():
                    if client != client_address:
                        self.sock.sendto(broadcast_message.encode('utf-8'), client)
            except Exception as e:
                self.sock.sendto("BROADCAST_FAIL: Decryption error.".encode('utf-8'), client_address)
        else:
            text = message.strip()
            print(f"[MESSAGE] From {username} ({client_address}): {text}")
            broadcast_message = f"INCOMING <From {username}>: {text}"
            for client, user in self.clients.items():
                if user != username:
                    self.sock.sendto(broadcast_message.encode('utf-8'), client)

    def handle_signup(self, message, client_address):
        """Handle SIGNUP requests."""
        try:
            _, username, password = message.split(":")
            if username in self.credentials:
                response = "SIGNUP_FAIL: Username already exists."
                print(f"[SIGNUP_FAIL] {client_address} tried to register with existing username '{username}'")
            else:
                salt, hashed_password = self.hash_password(password)
                self.credentials[username] = {"salt": salt, "hashed_password": hashed_password}
                response = "SIGNUP_OK: Registration successful."
                print(f"[SIGNUP_OK] {client_address} registered successfully with username '{username}'")

                # Save user credentials to file
                with open("credentials.json", "w") as f:
                    json.dump(self.credentials, f)

            self.sock.sendto(response.encode('utf-8'), client_address)
        except ValueError:
            response = "SIGNUP_FAIL: Invalid format."
            self.sock.sendto(response.encode('utf-8'), client_address)

    def handle_signin(self, message, client_address):
        """Handle SIGNIN requests."""
        try:
            _, username, password = message.split(":")
            if username in self.credentials:
                user_data = self.credentials[username]
                salt = user_data["salt"]
                hashed_password = user_data["hashed_password"]

                if self.verify_password(password, salt, hashed_password):
                    self.clients[client_address] = username
                    assigned_port = self.assign_port(username)
                    response = f"GREETINGS: Welcome {username}! Your assigned port is {assigned_port}. You can now start messaging."
                    print(f"[SIGNIN_OK] {client_address} authenticated successfully as '{username}' with port {assigned_port}")
                    self.sock.sendto(response.encode('utf-8'), client_address)
                else:
                    response = "SIGNIN_FAIL: Invalid password."
                    print(f"[SIGNIN_FAIL] {client_address} failed to authenticate as '{username}'")
            else:
                response = "SIGNIN_FAIL: Username not found."
                print(f"[SIGNIN_FAIL] {client_address} tried to authenticate with non-existent username '{username}'")

            self.sock.sendto(response.encode('utf-8'), client_address)
        except ValueError:
            response = "SIGNIN_FAIL: Invalid format."
            self.sock.sendto(response.encode('utf-8'), client_address)

    def get_client_address_by_username(self, username):
        for addr, user in self.clients.items():
            if user == username:
                return addr
        return None

# AES fonksiyonları
def encrypt_message(key, plaintext):
    cipher = AES.new(key, AES.MODE_CBC)
    ct_bytes = cipher.encrypt(pad(plaintext.encode(), AES.block_size))
    return cipher.iv + ct_bytes  # IV'yi şifreli metne ekle

def decrypt_message(key, ciphertext):
    # ciphertext artık base64 string olarak geliyor, önce decode et
    raw = base64.b64decode(ciphertext)
    iv = raw[:AES.block_size]
    ct = raw[AES.block_size:]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    plaintext = unpad(cipher.decrypt(ct), AES.block_size)
    return plaintext.decode()

if __name__ == "__main__":
    port = 12345
    print(f"[INFO] Using default port: {port}")
    server = ChatServer(port)
    server.run()
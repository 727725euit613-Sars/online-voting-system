from cryptography.fernet import Fernet
import os

# Store key safely (creates once)
KEY_FILE = "secret.key"

def load_key():
    if not os.path.exists(KEY_FILE):
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as f:
            f.write(key)
    else:
        with open(KEY_FILE, "rb") as f:
            key = f.read()
    return key

cipher = Fernet(load_key())

def encrypt_vote(vote):
    return cipher.encrypt(vote.encode())

def decrypt_vote(encrypted_vote):
    return cipher.decrypt(encrypted_vote).decode()
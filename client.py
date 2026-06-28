import socket
import json
import secrets
import os
import time
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


HOST = "127.0.0.1"
PORT = 8000


def bootstrap(client_id, domain):
    message = {
        "client_id": client_id,
        "domain": domain
    }

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        s.sendall(json.dumps(message).encode())

        data = s.recv(4096)
        if not data:
            raise Exception("Bootstrap server closed connection")

        return json.loads(data.decode())


def send_client_hello(sock, public_key, client_id):
    nonce = secrets.token_hex(16)
    aes_key = os.urandom(32)
    aesgcm = AESGCM(aes_key)

    client_hello = {
        "type": "CLIENT_HELLO",
        "client_id": client_id,
        "nonce": nonce,
        "aes_key": aes_key.hex()
    }

    plaintext = json.dumps(client_hello).encode()

    ciphertext = public_key.encrypt(
        plaintext,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    sock.sendall(ciphertext)

    print("[APP] New session established")
    return aes_key, aesgcm


def receive_message(sock, aesgcm):
    try:
        data = sock.recv(4096)
        if not data:
            return None

        response = json.loads(data.decode())

        nonce = bytes.fromhex(response["nonce"])
        ciphertext = bytes.fromhex(response["ciphertext"])

        plaintext = aesgcm.decrypt(nonce, ciphertext, None)
        return json.loads(plaintext.decode())

    except json.JSONDecodeError:
        print("[ERROR] Invalid JSON received")
        return None

    except Exception as e:
        print(f"[ERROR] Decryption/receive failed: {e}")
        return None
    
def send_message(sock, aesgcm, client_id, msg, message_id):
    message = {
        "message_id": message_id,
        "type": "MESSAGE",
        "message": msg
    }

    plaintext = json.dumps(message).encode()
    nonce = os.urandom(12)

    ciphertext = aesgcm.encrypt(nonce, plaintext, None)

    payload = {
        "client_id": client_id,
        "nonce": nonce.hex(),
        "ciphertext": ciphertext.hex()
    }

    sock.sendall(json.dumps(payload).encode())


def connect_to_app(app_ip, app_port, public_key, client_id):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((app_ip, app_port))

    aes_key, aesgcm = send_client_hello(sock, public_key, client_id)

    return sock, aesgcm


def main():
    client_id = input("Client ID: ")
    if client_id == "quit":
        return

    domain = input("Domain: ")

    response = bootstrap(client_id, domain)
    print("[BOOTSTRAP]", response)

    if response.get("status") != "success":
        print("Bootstrap failed")
        return

    public_key = serialization.load_pem_public_key(
        response["public_key"].encode()
    )

    app_ip = response["ip_address"]
    app_port = response["port"]

    sock, aesgcm = connect_to_app(app_ip, app_port, public_key, client_id)

    print("[APP] Connected to application server")

    message_id = 1

    while True:
        server_message = receive_message(sock, aesgcm)

        if server_message is None:
            print("[APP] Server disconnected")
            break

        print("Server:", server_message)

        if server_message.get("type") == "SESSION_EXPIRED":
            print("[APP] Session expired. Reconnecting...")

            sock.close()
            sock, aesgcm = connect_to_app(app_ip, app_port, public_key, client_id)

            message_id = 1
            continue

        msg = input("> ")

        send_message(sock, aesgcm, client_id, msg, message_id)

        if msg.lower() == "quit":
            sock.close()
            break

        message_id += 1


if __name__ == "__main__":
    main()
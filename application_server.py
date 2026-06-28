import socket
import queries
import json
import time
import os
import threading
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


HOST = "127.0.0.1"
PORT = 5001
SESSION_LIFETIME = 60
SOCKET_TIMEOUT = 3600


def log(component, message):
    print(f"[{component}] {message}")


with open("private_key.pem", "rb") as f:
    private_key = serialization.load_pem_private_key(
        f.read(),
        password=None
    )

log("APP", "Private key loaded")

with open("public_key.pem", "r") as f:
    public_key = f.read()


queries.update_domain(
    domain_name="example.com",
    ip_address="127.0.0.1",
    port=PORT,
    public_key=public_key
)

log("APP", "Domain registration updated")


sessions = {}
used_nonces = {}

session_lock = threading.Lock()
nonce_lock = threading.Lock()


def cleanup_nonces():
    now = time.time()

    with nonce_lock:
        for nonce in list(used_nonces.keys()):
            if now - used_nonces[nonce] > 60:
                del used_nonces[nonce]


def check_nonce(nonce):
    cleanup_nonces()

    with nonce_lock:

        if nonce in used_nonces:
            return False

        used_nonces[nonce] = time.time()

    return True


def send_encrypted(conn, aesgcm, payload):

    nonce = os.urandom(12)

    ciphertext = aesgcm.encrypt(
        nonce,
        json.dumps(payload).encode(),
        None
    )

    response = {
        "nonce": nonce.hex(),
        "ciphertext": ciphertext.hex()
    }

    conn.sendall(json.dumps(response).encode())


def handle_client(conn, addr):

    client_id = None

    log("APP", f"Connection from {addr}")

    conn.settimeout(SOCKET_TIMEOUT)

    try:
        data = conn.recv(4096)

        if not data:
            return

        try:
            plaintext = private_key.decrypt(
                data,
                padding.OAEP(
                    mgf=padding.MGF1(
                        algorithm=hashes.SHA256()
                    ),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )

        except Exception as e:
            log("APP", f"Handshake decryption failed: {e}")
            return

        try:
            client_hello = json.loads(plaintext.decode())

        except json.JSONDecodeError:
            log("APP", "Invalid JSON in CLIENT_HELLO")
            return

        log("APP", f"CLIENT_HELLO: {client_hello}")


        nonce = client_hello.get("nonce")
        client_id = client_hello.get("client_id")
        aes_key_hex = client_hello.get("aes_key")

        if not nonce or not client_id or not aes_key_hex:
            log("APP", "Malformed CLIENT_HELLO")
            return

        if not check_nonce(nonce):

            log("APP", "Replay attack detected")

            conn.sendall(json.dumps({
                "status": "error",
                "message": "Replay detected"
            }).encode())

            return

        try:
            aes_key = bytes.fromhex(aes_key_hex)

        except ValueError:
            log("APP", "Invalid AES key format")
            return

        aesgcm = AESGCM(aes_key)

        with session_lock:

            sessions[client_id] = {
                "aes_key": aes_key,
                "nonce": nonce,
                "last_message_id": 0,
                "created_at": time.time(),
                "expires_at": time.time() + SESSION_LIFETIME
            }

        log("APP", f"Session established for {client_id}")

        send_encrypted(
            conn,
            aesgcm,
            {
                "type": "SERVER_HELLO",
                "message": "Session established"
            }
        )

        while True:

            try:
                data = conn.recv(4096)

            except socket.timeout:
                log("APP", f"Connection timeout: {client_id}")
                break

            if not data:
                log("APP", f"Client disconnected: {client_id}")
                break

            try:
                encrypted_message = json.loads(data.decode())

            except json.JSONDecodeError:
                log("APP", "Invalid JSON message")
                continue

            with session_lock:
                session = sessions.get(client_id)

            if not session:
                log("APP", "Session not found")
                break

            if time.time() > session["expires_at"]:

                send_encrypted(
                    conn,
                    aesgcm,
                    {
                        "type": "SESSION_EXPIRED",
                        "message": "Session key expired. Perform handshake again."
                    }
                )

                with session_lock:
                    sessions.pop(client_id, None)

                log("APP", f"Session expired for {client_id}")

                break

            try:

                nonce = bytes.fromhex(
                    encrypted_message["nonce"]
                )

                ciphertext = bytes.fromhex(
                    encrypted_message["ciphertext"]
                )

                plaintext = aesgcm.decrypt(
                    nonce,
                    ciphertext,
                    None
                )

                message = json.loads(
                    plaintext.decode()
                )

            except Exception as e:

                log("APP", f"Message decryption failed: {e}")
                continue

            log("APP", f"Received: {message}")


            message_id = message.get("message_id")

            if message_id != session["last_message_id"] + 1:

                send_encrypted(
                    conn,
                    aesgcm,
                    {
                        "type": "ERROR",
                        "message": "Replay attack detected"
                    }
                )

                continue

            session["last_message_id"] = message_id


            user_message = message.get("message", "")

            if user_message.lower() == "quit":

                log("APP", f"Client {client_id} ended session")

                with session_lock:
                    sessions.pop(client_id, None)

                break

            log("APP", f"{client_id}: {user_message}")


            reply_text = input("Reply> ")

            send_encrypted(
                conn,
                aesgcm,
                {
                    "type": "MESSAGE",
                    "message": reply_text
                }
            )

    except Exception as e:

        log("APP", f"Unexpected error: {e}")

    finally:

        if client_id:

            with session_lock:
                sessions.pop(client_id, None)

        conn.close()

        log("APP", f"Session closed: {addr}")



def main():

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:

        server.bind((HOST, PORT))
        server.listen()

        log("APP", f"Listening on {HOST}:{PORT}")

        try:

            while True:

                conn, addr = server.accept()

                thread = threading.Thread(
                    target=handle_client,
                    args=(conn, addr),
                    daemon=True
                )

                thread.start()

                log(
                    "APP",
                    f"Active threads: {threading.active_count() - 1}"
                )

        except KeyboardInterrupt:

            log("APP", "Server shutting down...")


if __name__ == "__main__":
    main()
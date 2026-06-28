import socket
import json
import threading
import queries

HOST = "127.0.0.1"
PORT = 8000
SOCKET_TIMEOUT = 3600


def log(component, message):
    print(f"[{component}] {message}")


def send_response(conn, response):
    conn.sendall(json.dumps(response).encode())


def handle_client(conn, addr):

    log("BOOTSTRAP", f"Connected by {addr}")

    conn.settimeout(SOCKET_TIMEOUT)

    try:
        while True:

            try:
                data = conn.recv(1024)

                if not data:
                    break

            except socket.timeout:
                log("BOOTSTRAP", f"Connection timed out: {addr}")
                break

            try:
                message = json.loads(data.decode())

            except json.JSONDecodeError:

                send_response(conn, {
                    "status": "error",
                    "message": "Invalid JSON format"
                })

                continue

            log("BOOTSTRAP", f"Received: {message}")

            client_id = message.get("client_id")
            domain = message.get("domain")

            if client_id and domain:

                try:
                    record = queries.resolve_domain(domain)

                except Exception as e:

                    log("BOOTSTRAP", f"Database error: {e}")

                    send_response(conn, {
                        "status": "error",
                        "message": "Database error"
                    })

                    continue

                log("BOOTSTRAP", f"Record returned: {record}")

                if not record:

                    send_response(conn, {
                        "status": "error",
                        "message": f"Domain not found: {domain}"
                    })

                    continue

                ip_address, port, public_key = record

                send_response(conn, {
                    "status": "success",
                    "client_id": client_id,
                    "domain": domain,
                    "ip_address": ip_address,
                    "port": port,
                    "public_key": public_key
                })

                log("BOOTSTRAP", f"Resolved {domain}")

                continue

            if message.get("message") == "quit":

                send_response(conn, {
                    "status": "disconnecting",
                    "message": "Goodbye!"
                })

                break

            send_response(conn, {
                "status": "error",
                "message": "Invalid request"
            })

    except Exception as e:

        log("BOOTSTRAP", f"Unexpected error with {addr}: {e}")

    finally:

        conn.close()
        log("BOOTSTRAP", f"Connection closed: {addr}")


def main():

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:

        server_socket.bind((HOST, PORT))
        server_socket.listen()

        log("BOOTSTRAP", f"Server listening on {HOST}:{PORT}")

        try:
            while True:

                conn, addr = server_socket.accept()

                thread = threading.Thread(
                    target=handle_client,
                    args=(conn, addr),
                    daemon=True
                )

                thread.start()

                log(
                    "BOOTSTRAP",
                    f"Active client threads: {threading.active_count() - 1}"
                )

        except KeyboardInterrupt:

            log("BOOTSTRAP", "Server shutting down...")


if __name__ == "__main__":
    main()
# Custom Secure Communication Protocol using RSA and AES-GCM

## Project Overview

This project explores the design and implementation of a custom secure client-server communication protocol inspired by concepts used in modern transport security protocols such as TLS. It was developed to gain a practical understanding of how secure communication protocols establish trust, exchange cryptographic information, and protect data over untrusted networks. The system uses a Bootstrap Server for domain resolution and public key distribution, followed by a secure handshake process that establishes a shared AES session key between the client and the Application Server. Once the session is established, all subsequent communication is encrypted using AES-GCM. By implementing these components from scratch, the project demonstrates the fundamental concepts of secure handshakes, session establishment, encrypted communication, replay attack prevention, and session management in a simplified educational setting.

## Features

- **Bootstrap-Based Server Discovery** – Resolves domain names and provides the corresponding server IP address, port number, and public key.
- **RSA-Protected Handshake** – Encrypts the CLIENT_HELLO message using the server's RSA public key to securely exchange session information.
- **AES-GCM Encrypted Communication** – Uses a shared AES session key to provide confidential and authenticated communication between client and server.
- **Session Key Establishment** – Dynamically generates a new AES session key for each session.
- **Replay Attack Prevention** – Detects and rejects reused handshake nonces to prevent replay attacks.
- **Message Sequence Validation** – Uses message IDs to identify duplicate or out-of-order messages.
- **Session Management** – Maintains active sessions and automatically expires inactive or outdated sessions.
- **Multi-Threaded Server Architecture** – Supports multiple concurrent client connections using threads.
- **SQLite-Based Domain Registry** – Stores domain records, server information, and public keys for resolution.

## Architecture & Protocol Flow

### TLS 1.3 Handshake (Reference)

The TLS 1.3 handshake establishes a secure communication channel between a client and a server by negotiating cryptographic parameters and deriving shared session keys. The client initiates the connection by sending a ClientHello message containing its supported cipher suites, protocol versions, and key share. The server responds with a ServerHello, after which both parties derive a shared secret. The remaining handshake messages are encrypted, and once the handshake completes, all application data is exchanged securely using symmetric encryption.

<p align="center">
  <img src="images/tls_handshake.png" width="500">
</p>


### Custom Handshake Protocol

This project implements a simplified handshake inspired by TLS concepts. After obtaining the server's public key from the Bootstrap Server, the client generates a new AES session key and includes it in a CLIENT_HELLO message. The entire CLIENT_HELLO is encrypted using the server's RSA public key before transmission. Once decrypted by the Application Server, the shared AES session key is stored and used to establish a secure session. The server then responds with an AES-GCM encrypted SERVER_HELLO, after which all communication is encrypted using the shared session key.

<p align="center">
  <img src="images/custom_secure_flow.png" width="500">
</p>


### System Architecture

The system consists of three primary components: the Client, the Bootstrap Server, and the Application Server. The client first contacts the Bootstrap Server with a domain name. The Bootstrap Server performs a database lookup and returns the corresponding IP address, port number, and RSA public key of the Application Server. Using this information, the client establishes a secure connection with the Application Server through the custom handshake protocol and subsequently exchanges encrypted messages using AES-GCM.

<p align="center">
  <img src="images/architecture.png" width="600">
</p>

## Design Differences from TLS 1.3

This project is inspired by the TLS 1.3 handshake but adopts a simplified design to demonstrate the core concepts of secure session establishment and encrypted communication. In a standard TLS 1.3 handshake, the initial ClientHello message is transmitted in plaintext because it contains the information required for the client and server to negotiate cryptographic parameters and establish a shared secret. Once the ServerHello is exchanged, the remaining handshake messages are encrypted.

In contrast, this implementation introduces a Bootstrap Server that provides the client with the Application Server's RSA public key before the handshake begins. Since the client already possesses the server's public key, it encrypts the entire CLIENT_HELLO message using RSA, including the newly generated AES session key. This provides greater confidentiality for the initial handshake by preventing an observer from viewing its contents.

After the handshake, both implementations rely on symmetric encryption for efficient and secure communication. However, unlike TLS 1.3, this project does not implement features such as certificate-based authentication, ephemeral Diffie–Hellman key exchange, or Perfect Forward Secrecy. Instead, it focuses on providing a clear and educational demonstration of secure key exchange, session establishment, encrypted communication, replay attack prevention, and session management using a simplified protocol.


## Security Features

- **RSA-Protected Handshake** – The CLIENT_HELLO message is encrypted using the Application Server's RSA public key, allowing the AES session key to be exchanged securely.

- **AES-GCM Encrypted Communication** – Once the handshake is complete, all subsequent communication is encrypted using AES-GCM, providing both confidentiality and message integrity.

- **Session Key Establishment** – A new AES session key is generated for every client session, ensuring that each session uses a unique encryption key.

- **Replay Attack Prevention** – Random nonces are validated during the handshake to detect and reject replayed CLIENT_HELLO messages.

- **Message Sequence Validation** – Message IDs are used to detect duplicate or out-of-order messages during an active session.

- **Session Management** – Active sessions are maintained on the server and automatically expire after a predefined timeout, requiring a new handshake to establish a fresh session.

- **Multi-Threaded Server Support** – The Bootstrap Server and Application Server handle multiple client connections concurrently using threads.



## Setup and Execution

## Setup and Execution

Follow the steps below to set up and run the project.

### 1. Clone the Repository

Clone the repository and navigate to the project directory.

```bash
git clone <repository-url>
cd <repository-name>
```

### 2. Install Dependencies

Install the required Python package using the provided `requirements.txt` file.

```bash
pip install -r requirements.txt
```

### 3. Initialize the Database

Run the database setup script to create the SQLite database.

```bash
python3 set_up.py
```

This generates:

- `bootstrap.db`

### 4. Generate the RSA Key Pair

Generate the RSA public and private keys required by the Application Server.

```bash
python3 generate_keys.py
```

This generates:

- `private_key.pem`
- `public_key.pem`

### 5. Start the Bootstrap Server

Open a new terminal and start the Bootstrap Server.
o
```bash
python3 bootstrap_server.py
```

The Bootstrap Server listens for domain resolution requests from clients.

### 6. Start the Application Server

Open another terminal and start the Application Server.

```bash
python3 application_server.py
```

The Application Server loads the generated RSA keys, registers its information with the Bootstrap Server database, and waits for secure client connections.

### 7. Start the Client

Open a third terminal and run the client.

```bash
python3 client.py
```

When prompted, enter the **Client ID** and the **Domain Name** (for example, `example.com`).

The client will:

1. Contact the Bootstrap Server to resolve the domain.
2. Receive the Application Server's IP address, port number, and RSA public key.
3. Establish a secure session with the Application Server.
4. Begin encrypted communication using the negotiated AES session key.


## Demonstration

This section demonstrates the complete workflow of the project through terminal outputs and Wireshark captures. The screenshots illustrate the domain resolution process, secure handshake, encrypted communication, multi-client support, and session management.

### Bootstrap Server Communication

The client first contacts the Bootstrap Server with the requested domain name. The Bootstrap Server resolves the domain using the SQLite database and returns the corresponding Application Server's IP address, port number, and RSA public key.

#### Client Request

![Client → Bootstrap Server](images/client%20-%20bootsrap%20server%20wireshark%20traffic.png)

#### Bootstrap Server Response

![Bootstrap Response](images/bootstrap%20server%20response%20to%20client.png)

#### Bootstrap Server

![Bootstrap Server](images/bootstrap%20server%20terminal.png)

#### Wireshark Capture

![Bootstrap Wireshark](images/client%20-%20bootstrap%20server%20conversation.png)


### Secure Session Establishment

After obtaining the Application Server's details, the client establishes a secure connection by transmitting an RSA-encrypted CLIENT_HELLO containing the generated AES session key. The Application Server decrypts the message and establishes a secure session.

#### Client

![Client](images/client%20terminal.png)

#### Application Server

![Application Server](images/application%20server%20terminal.png)

#### Wireshark Capture

![Encrypted ClientHello](images/client%20-%20application%20server,%20encrypted%20client%20hello%20on%20wireshark.png)


### Encrypted Client–Server Communication

Once the handshake is complete, both the client and the Application Server communicate using the shared AES-GCM session key. All application messages remain encrypted while in transit.

#### Application Server

![Application Server Reply](images/application%20server%20response%20to%20client.png)

#### Conversation captured on Wireshark  

![Client-Application server Conversation](images/client%20-%20application%20server%20conversation.png)


### Session Expiration and Re-establishment

When the session expires, the Application Server notifies the client. The client automatically performs the handshake again, establishes a new AES session key, and resumes secure communication.

#### Client

![Client Session Expired](images/client%20session%20expired%20terminal.png)

#### Application Server

![Application Server Session Expired](images/application%20server%20session%20expired%20terminal.png)

#### Wireshark Capture

![Session Expired](images/session%20expired%20on%20wireshark%20traffic.png)

The Wireshark capture shows that the original TCP connection is gracefully terminated after the session expires. A new TCP three-way handshake (SYN → SYN/ACK → ACK) is then initiated, followed by the secure handshake to establish a new AES session key. This demonstrates that a fresh secure session is created rather than reusing the expired one.


### Multiple Client Support

The Application Server supports multiple concurrent clients using multithreading. Each client establishes an independent AES session with the server.

#### Second Client

![Client 2](images/client%202%20terminal.png)

#### Application Server

![Application Server with Client 2](images/application%20server%20terminal%20with%20client%202%20started.png)

#### Client–Server Communication

![Client 2 Conversation](images/client%202%20-%20application%20server%20conversation.png)

#### Wireshark Capture

![Multiple Clients](images/starting%20another%20client%20-%20traffic%20on%20wireshark.png)
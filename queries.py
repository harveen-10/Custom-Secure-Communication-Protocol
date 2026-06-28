import sqlite3

def resolve_domain(domain_name): # gettting the IP address, port and public key of the domain from the database.

    conn = sqlite3.connect("bootstrap.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT ip_address, port, public_key
        FROM domains
        WHERE domain_name = ?
    """, (domain_name,))

    result = cursor.fetchone()

    conn.close()

    return result


def insert_domain( 
    domain_name,
    ip_address,
    port,
    public_key
):  # inserting a new domain into the database.

    conn = sqlite3.connect("bootstrap.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO domains
        (
            domain_name,
            ip_address,
            port,
            public_key
        )
        VALUES (?, ?, ?, ?)
    """, (
        domain_name,
        ip_address,
        port,
        public_key
    ))

    conn.commit()
    conn.close()

def update_domain(
    domain_name,
    ip_address,
    port,
    public_key
): # updating the IP address, port and public key of an existing domain in the database.

    conn = sqlite3.connect("bootstrap.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE domains
        SET
            ip_address = ?,
            port = ?,
            public_key = ?
        WHERE domain_name = ?
    """, (
        ip_address,
        port,
        public_key,
        domain_name
    ))

    conn.commit()
    conn.close()

def delete_domain(domain_name): # deleting a domain from the database.

    conn = sqlite3.connect("bootstrap.db")
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM domains
        WHERE domain_name = ?
    """, (domain_name,))

    conn.commit()
    conn.close()

def domain_exists(domain_name): # checking if a domain exists in the database. Returns True if the domain exists, False otherwise.

    conn = sqlite3.connect("bootstrap.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 1
        FROM domains
        WHERE domain_name = ?
    """, (domain_name,))

    result = cursor.fetchone()

    conn.close()

    return result is not None
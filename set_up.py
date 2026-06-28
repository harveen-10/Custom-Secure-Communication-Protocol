import sqlite3

# This code is run only once in the beginning to set up the database. It creates the necessary tables and populates them with some initial data. After running this code, the database will be ready for use by the server and clients in the DNS project.

conn = sqlite3.connect("bootstrap.db") # Tells to open a file named "bootstrap.db" as a SQLite database. If the file does not exist, it will be created. This connection object (conn) is used to interact with the database, allowing us to execute SQL commands and manage the database.
cursor = conn.cursor() # The connection opens communication. The cursor actually sends the SQL commands.

cursor.execute("PRAGMA foreign_keys = ON") # This command enables foreign key constraints in SQLite. By default, SQLite does not enforce foreign key constraints, so this command is necessary to ensure that the relationships between tables are maintained properly.

cursor.executescript("""
CREATE TABLE IF NOT EXISTS domains (
    domain_name TEXT PRIMARY KEY,
    ip_address TEXT,
    port INTEGER,
    public_key TEXT
);
""") 

# Insert domains
cursor.execute("""
INSERT OR IGNORE INTO domains
(domain_name, ip_address, port, public_key)
VALUES (?, ?, ?, ?)
""",
(
    "example.com",
    "127.0.0.1",
    5001,
    "PUBLIC_KEY_EXAMPLE"
))

cursor.execute("""
INSERT OR IGNORE INTO domains
(domain_name, ip_address, port, public_key)
VALUES (?, ?, ?, ?)
""",
(
    "google.com",
    "10.0.1.1",
    5001,
    "GOOGLE_PUBLIC_KEY"
))

cursor.execute("""
INSERT OR IGNORE INTO domains
(domain_name, ip_address, port, public_key)
VALUES (?, ?, ?, ?)
""",
(
    "chatgpt.com",
    "10.0.2.1",
    5002,
    "CHATGPT_PUBLIC_KEY"
))

conn.commit() # Commits the current transaction, saving all changes made to the database since the last commit. This is necessary to ensure that the inserted data is actually stored in the database file.
conn.close()

print("Database setup completed successfully.")

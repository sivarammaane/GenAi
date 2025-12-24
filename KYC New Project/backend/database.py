import sqlite3

DB_FILE = "kyc.db"

def get_db():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()

    # Users table
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    # KYC table
    c.execute("""
        CREATE TABLE IF NOT EXISTS kyc (
            user_id INTEGER PRIMARY KEY,
            address TEXT,
            phone_number TEXT,
            gender TEXT,
            dob TEXT,
            aadhaar_number TEXT,
            verified INTEGER,
            aadhar_image_path TEXT,
            photo_image_path TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.commit()
    conn.close()

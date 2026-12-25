

import sqlite3

# Create database and table
def create_database():
    conn = sqlite3.connect("records.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Add user and check duplicate records
def add_user(name, email):
    conn = sqlite3.connect("records.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE email = ?",
        (email,)
    )

    existing_user = cursor.fetchone()

    if existing_user:
        result = "Duplicate record! User already exists."

    else:
        cursor.execute(
            "INSERT INTO users (name, email) VALUES (?, ?)",
            (name, email)
        )

        conn.commit()
        result = "User added successfully!"

    conn.close()
    return result


# Display all stored users
def get_all_users():
    conn = sqlite3.connect("records.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()

    conn.close()
    return users


# Initialize database
create_database()

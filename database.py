import sqlite3
import os

os.makedirs(
    "database",
    exist_ok=True
)

DB_PATH = "database/safebox.db"


def connect():
    return sqlite3.connect(DB_PATH)


def create_tables():

    conn = connect()

    cursor = conn.cursor()

    # Users Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        username TEXT UNIQUE,

        password TEXT,

        created_at TIMESTAMP
        DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Analysis Logs Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS analysis_logs(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        username TEXT,

        action TEXT,

        timestamp TIMESTAMP
        DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Reports Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS reports(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        username TEXT,

        filename TEXT,

        threat_score INTEGER,

        risk_level TEXT,

        created_at TIMESTAMP
        DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()

    conn.close()

    print("Threat Vision Database Ready")


if __name__ == "__main__":

    create_tables()
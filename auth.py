import sqlite3
import hashlib

DB_PATH = "database/safebox.db"


def hash_password(password):

    return hashlib.sha256(
        password.encode()
    ).hexdigest()


def register(
        username,
        password):

    conn = sqlite3.connect(
        DB_PATH
    )

    cursor = conn.cursor()

    hashed = hash_password(
        password
    )

    try:

        cursor.execute(
            """
            INSERT INTO users(
            username,
            password
            )

            VALUES (?,?)
            """,
            (
                username,
                hashed
            )
        )

        conn.commit()

        conn.close()

        return True

    except:

        conn.close()

        return False


def login(
        username,
        password):

    conn = sqlite3.connect(
        DB_PATH
    )

    cursor = conn.cursor()

    hashed = hash_password(
        password
    )

    cursor.execute(
        """
        SELECT *
        FROM users

        WHERE username=?
        AND password=?
        """,
        (
            username,
            hashed
        )
    )

    result = cursor.fetchone()

    conn.close()

    return result is not None
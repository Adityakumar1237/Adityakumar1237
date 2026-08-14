from datetime import datetime

import sqlite3

import os

os.makedirs(
    "logs",
    exist_ok=True
)

DB_PATH = "database/safebox.db"

LOG_FILE = "logs/activity.log"


def write_log(
        username,
        action):

    timestamp = datetime.now()

    message = (
        f"[{timestamp}] "
        f"{username} -> "
        f"{action}\n"
    )

    with open(
        "logs/activity.log",
        "a",
        encoding="utf-8"
    ) as file:

        file.write(
            message
        )

    conn = sqlite3.connect(
        DB_PATH
    )

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO
        analysis_logs(

        username,
        action

        )

        VALUES (?,?)
        """,
        (
            username,
            action
        )
    )

    conn.commit()

    conn.close()


def log_analysis(username, filename):

    write_log(
        username,
        f"Analyzed File: {filename}"
    )
def log_threat(
        username,
        filename,
        score):

    write_log(
        username,
        f"Threat Analysis: "
        f"{filename} "
        f"Score={score}"
    )
def get_logs():

    conn = sqlite3.connect(
        DB_PATH
    )

    cursor = conn.cursor()

    cursor.execute("""
    SELECT *
    FROM analysis_logs
    ORDER BY id DESC
    """)

    data = cursor.fetchall()

    conn.close()

    return data
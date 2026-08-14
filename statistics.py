import sqlite3

DB_PATH = "database/Threat Vision.db"


def get_statistics():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # total users
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    # total logs
    cursor.execute("SELECT COUNT(*) FROM analysis_logs")
    total_logs = cursor.fetchone()[0]

    # HIGH risk logs
    cursor.execute("SELECT COUNT(*) FROM analysis_logs WHERE action LIKE '%HIGH%'")
    high = cursor.fetchone()[0]

    # MEDIUM risk logs
    cursor.execute("SELECT COUNT(*) FROM analysis_logs WHERE action LIKE '%MEDIUM%'")
    medium = cursor.fetchone()[0]

    # LOW risk logs
    cursor.execute("SELECT COUNT(*) FROM analysis_logs WHERE action LIKE '%LOW%' OR action LIKE '%SAFE%'")
    low = cursor.fetchone()[0]

    conn.close()

    return {
        "users": total_users,
        "logs": total_logs,
        "high": high,
        "medium": medium,
        "low": low
    }
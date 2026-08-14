from database import connect

conn = connect()
cursor = conn.cursor()

cursor.execute("""
SELECT username, filename, threat_score, risk_level
FROM reports
""")

rows = cursor.fetchall()

print("Total Records:", len(rows))

for row in rows:
    print(row)

conn.close()
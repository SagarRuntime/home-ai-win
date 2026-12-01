import sqlite3
import os

db = os.path.join('webui', 'data', 'webui.db')
if not os.path.exists(db):
    print("DB not found at:", db)
    exit(1)

conn = sqlite3.connect(db)
cur = conn.cursor()

cur.execute("SELECT id, name FROM tool")
tools = cur.fetchall()
print("Tools in DB:", tools)

cur.execute("DELETE FROM tool")
conn.commit()
conn.close()
print("All tools deleted. Restart start.bat now.")

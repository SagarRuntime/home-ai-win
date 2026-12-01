import sqlite3
import os

db = os.path.join('webui', 'data', 'webui.db')
if not os.path.exists(db):
    print("DB not found at:", db)
    exit(1)

conn = sqlite3.connect(db)
cur = conn.cursor()

# Show and delete tools
cur.execute("SELECT id, name FROM tool")
tools = cur.fetchall()
print("Tools found:", tools)
cur.execute("DELETE FROM tool")

# Show and delete functions
try:
    cur.execute("SELECT id, name FROM function")
    funcs = cur.fetchall()
    print("Functions found:", funcs)
    cur.execute("DELETE FROM function")
except:
    print("No function table found")

# Show and delete memories
try:
    cur.execute("SELECT id FROM memory")
    mems = cur.fetchall()
    print("Memories found:", len(mems))
    cur.execute("DELETE FROM memory")
except:
    print("No memory table found")

conn.commit()
conn.close()
print("Done. All tools, functions and memories cleared. Restart start.bat now.")

import sqlite3

conn = sqlite3.connect("learning_engine.db")
cur = conn.cursor()

cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cur.fetchall()

print("\nTables in database:\n")
for t in tables:
    print("-", t[0])

conn.close()

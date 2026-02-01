import sqlite3
conn = sqlite3.connect("my_journal.db")
print(conn.execute("SELECT * FROM journal_entries LIMIT 3").fetchall())
conn.close()

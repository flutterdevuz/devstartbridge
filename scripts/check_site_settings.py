import sqlite3

conn = sqlite3.connect('devstart_bridge.db')
c = conn.cursor()
c.execute("SELECT key, value FROM site_settings")
for row in c.fetchall():
    print("KEY:", row[0])
    if row[0] == 'steps':
        print("VALUE:", row[1])

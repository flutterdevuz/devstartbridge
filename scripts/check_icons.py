import sqlite3
import json

conn = sqlite3.connect('devstart_bridge.db')
c = conn.cursor()
c.execute("SELECT value FROM site_settings WHERE key = 'steps'")
row = c.fetchone()
if row:
    d = json.loads(row[0])
    print('step1_icon:', d.get('step1_icon'))
    print('step2_icon:', d.get('step2_icon'))
    print('step3_icon:', d.get('step3_icon'))

import sqlite3

conn = sqlite3.connect('devstart_bridge.db')
c = conn.cursor()
c.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in c.fetchall()]

for t in tables:
    try:
        c.execute(f"PRAGMA table_info({t})")
        cols = [col[1] for col in c.fetchall()]
        for col in cols:
            try:
                c.execute(f"SELECT rowid, {col} FROM {t} WHERE {col} LIKE '%StartupBridge%'")
                rows = c.fetchall()
                for rid, val in rows:
                    new_val = val.replace('StartupBridge', 'DevStartBridge')
                    c.execute(f"UPDATE {t} SET {col} = ? WHERE rowid = ?", (new_val, rid))
                    print(f"Updated {t}.{col} row {rid}")
            except Exception:
                pass
    except Exception:
        pass
conn.commit()
conn.close()
print("All tables checked and cleaned!")

import sqlite3
import json

conn = sqlite3.connect('devstart_bridge.db')
c = conn.cursor()
c.execute("SELECT value FROM site_settings WHERE key = 'steps'")
row = c.fetchone()
if row:
    data = json.loads(row[0])
    data["step1_icon"] = '<svg viewBox="0 0 270 215" width="100%" height="100%" fill="currentColor" preserveAspectRatio="none"><circle cx="236" cy="30" r="22"/><path d="M 270 48 C 244 52 222 68 222 90 C 222 106 226 116 234 122 L 270 98 Z"/></svg>'
    data["step2_icon"] = '<svg viewBox="0 0 270 215" width="100%" height="100%" fill="currentColor" preserveAspectRatio="none"><path d="M 230 0 L 219 42 C 217 53 217 60 217 67 L 231 88 L 257 72 C 259 54 261 48 270 6 L 270 0 Z"/><path d="M 235 98 C 231 100 231 105 236 106 L 270 82 L 270 73 Z"/></svg>'
    data["step3_icon"] = '<svg viewBox="0 0 270 215" width="100%" height="100%" fill="currentColor" preserveAspectRatio="none"><path d="M 215 -10 Q 221 6 238 12 Q 221 18 215 34 Q 209 18 192 12 Q 209 6 215 -10 Z"/><path d="M 268 -20 Q 277 12 305 21 Q 277 30 268 62 Q 259 30 231 21 Q 259 12 268 -20 Z"/></svg>'
    c.execute("UPDATE site_settings SET value = ? WHERE key = 'steps'", (json.dumps(data),))
    conn.commit()
    print("Successfully updated steps in devstart_bridge.db!")
else:
    print("Steps row not found!")
conn.close()

import sqlite3

# 1. Update SQLite database
conn = sqlite3.connect('devstart_bridge.db')
c = conn.cursor()
c.execute("SELECT key, value FROM site_settings")
rows = c.fetchall()
for k, v in rows:
    if 'StartupBridge' in v:
        new_v = v.replace('StartupBridge', 'DevStartBridge')
        c.execute("UPDATE site_settings SET value = ? WHERE key = ?", (new_v, k))
        print(f"Updated db setting: {k}")
conn.commit()
conn.close()

# 2. Update code files
files = [
    'web/index.html',
    'web/admin.html',
    'web/admin.js',
    'app/services/site_settings_service.py',
    'app/services/ai_evaluator.py',
    'app/services/matching_engine.py',
    'app/api/v1/endpoints/ai_assistant.py',
    'seed_data.py'
]

for fp in files:
    try:
        with open(fp, 'r', encoding='utf-8') as f:
            content = f.read()
        if 'StartupBridge' in content:
            new_content = content.replace('StartupBridge', 'DevStartBridge')
            with open(fp, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print(f"Replaced StartupBridge in: {fp}")
    except Exception as e:
        print(f"Error updating {fp}: {e}")

print("All replacements done!")

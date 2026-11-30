import sqlite3
import os
import shutil

db_path = r"C:\Users\mobil\Desktop\devstart brige-beckend\devstart_bridge.db"
con = sqlite3.connect(db_path)
cur = con.cursor()

# 1. Integrity check
cur.execute("PRAGMA integrity_check")
integrity = cur.fetchall()
print("Integrity check:", integrity)

# 2. Foreign key check
cur.execute("PRAGMA foreign_key_check")
fk_violations = cur.fetchall()
print("Foreign key violations:", len(fk_violations), fk_violations)

# 3. Tables summary
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [row[0] for row in cur.fetchall()]
print("Total tables:", len(tables), tables)

# 4. Check notifications
cur.execute("SELECT COUNT(*) FROM notifications WHERE user_id NOT IN (SELECT id FROM users)")
orphan_notifs = cur.fetchone()[0]

cur.execute("SELECT id, user_id, title, is_read, created_at FROM notifications")
all_notifs = cur.fetchall()
print(f"Total notifications in DB: {len(all_notifs)}, orphan: {orphan_notifs}")
for n in all_notifs:
    print("  Notification:", n)

# 5. Check duplicate invitations
cur.execute("""
    SELECT project_role_id, sender_id, COUNT(*) 
    FROM invitations 
    WHERE project_role_id IS NOT NULL 
    GROUP BY project_role_id, sender_id 
    HAVING COUNT(*) > 1
""")
dup_invites = cur.fetchall()
print("Duplicate invitations:", len(dup_invites), dup_invites)

# 6. Check orphan records across all relationships
orphan_checks = [
    ("invitations", "project_id", "projects", "id"),
    ("invitations", "sender_id", "users", "id"),
    ("invitations", "recipient_id", "users", "id"),
    ("project_roles", "project_id", "projects", "id"),
    ("project_evaluations", "project_id", "projects", "id"),
    ("specialist_profiles", "user_id", "users", "id"),
    ("mentor_profiles", "user_id", "users", "id"),
    ("projects", "founder_id", "users", "id"),
    ("digital_contracts", "project_id", "projects", "id"),
    ("chat_messages", "sender_id", "users", "id"),
]

for table, col, ref_table, ref_col in orphan_checks:
    cur.execute(f"SELECT COUNT(*) FROM {table} WHERE {col} IS NOT NULL AND {col} NOT IN (SELECT {ref_col} FROM {ref_table})")
    count = cur.fetchone()[0]
    if count > 0:
        print(f"ORPHAN FOUND: {table}.{col} -> {ref_table}.{ref_col}: {count} records")
    else:
        print(f"OK: {table}.{col} -> {ref_table}.{ref_col}")

con.close()

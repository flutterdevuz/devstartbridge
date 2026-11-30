import sqlite3
import os
import shutil
import datetime

db_path = r"C:\Users\mobil\Desktop\devstart brige-beckend\devstart_bridge.db"
backup_path = r"C:\Users\mobil\Desktop\devstart brige-beckend\devstart_bridge_backup_20261118.db"

# 1. Zaxira nusxa olish (Backup)
print(f"1. Zaxira nusxa olinmoqda: {backup_path}")
shutil.copy2(db_path, backup_path)
print("Backup muvaffaqiyatli saqlandi.")

con = sqlite3.connect(db_path)
cur = con.cursor()

# 2. Mavjud admin/superuser ni aniqlash
cur.execute("SELECT id FROM users WHERE is_superuser = 1 OR role = 'ADMIN' ORDER BY id ASC LIMIT 1")
admin_row = cur.fetchone()
admin_id = admin_row[0] if admin_row else 1

deleted_counts = {}

# 3. Orphan blog_posts: author_id mavjud bo'lmasa, admin_id ga biriktirish
cur.execute(f"UPDATE blog_posts SET author_id = {admin_id} WHERE author_id NOT IN (SELECT id FROM users)")
con.commit()
print("blog_posts author_id admin_id ga to'g'rilandi.")

# 4. Orphan notifications ni o'chirish
cur.execute("DELETE FROM notifications WHERE user_id NOT IN (SELECT id FROM users)")
deleted_counts["orphan_notifications"] = cur.rowcount

# 5. Soxta va keraksiz seed bildirishnomalarini tozalash
# "EduPay arizani qabul qildi!" va "GamePlay shartnoma yubordi." kabi soxta test yozuvlari
cur.execute("""
    DELETE FROM notifications 
    WHERE title IN ('EduPay arizani qabul qildi!', 'GamePlay shartnoma yubordi.', 'Platforma yangilandi!')
""")
deleted_counts["fake_seed_notifications"] = cur.rowcount

# 6. Orphan ai_assistant_messages va sessions
cur.execute("DELETE FROM ai_assistant_messages WHERE session_id NOT IN (SELECT id FROM ai_assistant_sessions)")
deleted_counts["orphan_ai_messages"] = cur.rowcount

cur.execute("DELETE FROM ai_assistant_sessions WHERE user_id NOT IN (SELECT id FROM users)")
deleted_counts["orphan_ai_sessions"] = cur.rowcount

cur.execute("DELETE FROM ai_assistant_messages WHERE session_id NOT IN (SELECT id FROM ai_assistant_sessions)")
deleted_counts["orphan_ai_messages_after_session"] = cur.rowcount

# 7. Orphan bookmarks
cur.execute("DELETE FROM bookmarks WHERE user_id NOT IN (SELECT id FROM users)")
deleted_counts["orphan_bookmarks"] = cur.rowcount

# 8. Orphan chat messages
cur.execute("DELETE FROM chat_messages WHERE sender_id NOT IN (SELECT id FROM users)")
deleted_counts["orphan_chat_messages"] = cur.rowcount

# 9. Duplicate "Ro'yxatdan o'tganingiz bilan tabriklaymiz!" yozuvlarini qisqartirish (har bir foydalanuvchiga maks 1 ta)
cur.execute("""
    DELETE FROM notifications 
    WHERE id NOT IN (
        SELECT MIN(id) FROM notifications GROUP BY user_id, title
    ) AND title LIKE "Ro'yxatdan o'tganingiz%"
""")
deleted_counts["duplicate_welcome_notifs"] = cur.rowcount

con.commit()

# 10. Tozalashdan keyingi tekshiruv
cur.execute("PRAGMA foreign_key_check")
remaining_fk = cur.fetchall()

cur.execute("SELECT COUNT(*) FROM notifications")
total_notifs = cur.fetchone()[0]

con.close()

print("\n--- TOZALASH NATIJASI ---")
for k, v in deleted_counts.items():
    print(f"  {k}: {v} ta o'chirildi/tozalandi")
print(f"Qolgan foreign key buzilishlari: {len(remaining_fk)}")
print(f"Bazadagi qolgan haqiqiy bildirishnomalar soni: {total_notifs}")
print("Bazani tozalash muvaffaqiyatli yakunlandi.")

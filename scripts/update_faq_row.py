import sqlite3

conn = sqlite3.connect('devstart_bridge.db')
c = conn.cursor()
c.execute("""
UPDATE faq_items 
SET question = 'DevStartBridge bepulmi?', 
    answer = 'Ha, MVP davrida barcha asosiy funksiyalar — AI baho, rol-xarita va takliflar — to''liq bepul.' 
WHERE id = 1
""")
conn.commit()

c.execute("SELECT id, question, answer FROM faq_items WHERE id = 1")
print("Row 1 now:", c.fetchone())
conn.close()

import sqlite3

# رقم الـ ID الذي حصلت عليه من بوت userinfobot
MY_USER_ID = 5281691599 

conn = sqlite3.connect('users.db')
conn.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY)")
conn.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (MY_USER_ID,))
conn.commit()
conn.close()

print(f"✅ تم إضافة المستخدم {MY_USER_ID} بنجاح إلى قاعدة البيانات!")
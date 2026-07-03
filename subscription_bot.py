import telebot
from telebot import types
import requests
import datetime as dt
import sqlite3
import threading
import time

# ==========================
# 🚨 1. الإعدادات والثوابت
# ==========================
BOT_TOKEN = "8391870048:AAF89E7NKBUHmJGEDOcSySsOmK7QyOSHGuY"
ADMIN_ID = 5281691599
BOT_USERNAME = "@ytx_signals_bot"

NOWPAYMENTS_API_KEY_PUBLIC = "4e46db0a-2786-492d-96ab-0d2c429738b8"
PAYMENT_AMOUNT_USD = 40.0
PAYMENT_CURRENCY = "trx"
WEBHOOK_URL_BASE = "https://unsentimentalized-illusory-robby.ngrok-free.dev/webhook/nowpayments"

bot = telebot.TeleBot(BOT_TOKEN)

# ==========================
# 🛠️ 2. قاعدة البيانات (SQLite)
# ==========================
def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (user_id INTEGER PRIMARY KEY, balance REAL, level TEXT, expiry_date TEXT, trades_count INTEGER)''')
    conn.commit()
    conn.close()

init_db()

# ==========================
# 3. وظائف الإدارة والاشتراكات
# ==========================
def get_user_data(user_id):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    data = c.fetchone()
    conn.close()
    return data

def save_user(user_id, balance=0, level="جديد", expiry=None, trades=0):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO users VALUES (?, ?, ?, ?, ?)", (user_id, balance, level, expiry, trades))
    conn.commit()
    conn.close()

# ==========================
# 4. معالجات التلغرام
# ==========================
@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.chat.id
    user = get_user_data(user_id)
    
    if not user:
        msg = bot.send_message(user_id, "أهلاً بك! ما هو رأس مالك الحالي بالدولار؟")
        bot.register_next_step_handler(msg, ask_level)
    else:
        bot.send_message(user_id, "أهلاً بك مجدداً في بوت YTX الاحترافي.")

def ask_level(message):
    balance = float(message.text)
    user_id = message.chat.id
    markup = types.ReplyKeyboardMarkup(one_time_keyboard=True)
    markup.add('خبير', 'متوسط', 'ضعيف', 'جديد')
    msg = bot.send_message(user_id, "ما هو مستواك التعليمي في التداول؟", reply_markup=markup)
    bot.register_next_step_handler(msg, lambda m: finish_reg(m, balance))

def finish_reg(message, balance):
    level = message.text
    user_id = message.chat.id
    save_user(user_id, balance, level, None, 0)
    
    if level == 'جديد':
        bot.send_message(user_id, "يجب البدء في مجتمع التداول أولاً. تواصل مع @YTX963 للتعلم وفتح حساب.")
    else:
        bot.send_message(user_id, f"تم حفظ بياناتك! (رأس مالك: {balance}$). ابدأ التداول الآن.")

# --- منطق الدفع (مدمج من كودك) ---
@bot.callback_query_handler(func=lambda call: call.data == 'subscribe')
def subscribe(call):
    # (هنا يوضع منطق إنشاء فاتورة NowPayments الذي أرسلته سابقاً)
    bot.send_message(call.message.chat.id, "جاري إنشاء فاتورة الدفع...")

# --- دالة إرسال الإشارات (يتم استدعاؤها من بوت التحليل) ---
def send_signal_to_user(user_id, signal_text):
    user = get_user_data(user_id)
    if not user: return
    
    balance = user[1]
    level = user[2]
    
    # إدارة رأس المال
    risk_amount = balance * 0.02
    
    msg = f"{signal_text}\n\n💰 *نصيحة إدارة المخاطر:* رأس مالك {balance}$، ننصح بدخول الصفقة بـ {risk_amount:.2f}$ (2%)."
    
    if level == 'خبير':
        msg += "\n⚠️ خبير: تأكد من صحة التحليل بنفسك."
    elif level == 'ضعيف':
        msg += "\n⚠️ تنبيه: هذا البوت ليس مسؤولاً عن الخسارة، تعلم الأساسيات."
        
    bot.send_message(user_id, msg, parse_mode="Markdown")

# ==========================
# 5. تشغيل البوت
# ==========================
print("🚀 بوت YTX الشامل يعمل الآن...")
bot.polling(non_stop=True)
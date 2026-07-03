import asyncio
import random
from telegram import Bot

# ===== إعدادات البوت =====
BOT_TOKEN = "8391870048:AAF89E7NKBUHmJGEDOcSySsOmK7QyOSHGuY"
CHAT_ID = "-1003251216922"

bot = Bot(token=BOT_TOKEN)

# ===== الأزواج =====
PAIRS = [
    "USD/BRL", "USD/PKR", "USD/INR", "CAD/JPY", "NZD/USD",
    "EUR/AUD", "AUD/JPY", "USD/NGN", "USD/ARS", "USD/BDT",
    "USD/MXN", "USD/TRY"
]

# ===== توليد إشارة عشوائية =====
def generate_signal():
    pair = random.choice(PAIRS)
    direction = random.choice(["🔼 شراء (Call)", "🔽 بيع (Put)"])
    duration = random.choice(["1 دقيقة", "5 دقائق"])
    confidence = random.randint(70, 95)

    signal = (
        f"📊 *إشارة تداول جديدة*\n\n"
        f"🔹 الزوج: {pair}\n"
        f"📈 الاتجاه: {direction}\n"
        f"⏱ المدة: {duration}\n"
        f"🎯 نسبة الثقة: {confidence}%\n\n"
        f"🤖 *YTX Smart Signal* | تداول بعلم… ما بعشوائي"
    )
    return signal

# ===== إرسال الإشارة إلى القناة =====
async def send_signal():
    signal = generate_signal()
    await bot.send_message(chat_id=CHAT_ID, text=signal, parse_mode="Markdown")
    print("✅ تم إرسال إشارة جديدة!")

# ===== الحلقة الأساسية =====
async def main():
    print("🚀 تم تشغيل البوت بنجاح، سيبدأ بإرسال الإشارات كل 10 دقائق...")
    while True:
        await send_signal()
        await asyncio.sleep(600)  # كل 10 دقائق

# ===== تشغيل البوت =====
if __name__ == "__main__":
    asyncio.run(main())
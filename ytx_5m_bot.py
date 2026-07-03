import asyncio
import yfinance as yf
from google import genai
from telegram import Bot
from telegram.request import HTTPXRequest
from datetime import datetime

BOT_TOKEN = "8391870048:AAF89E7NKBUHmJGEDOcSySsOmK7QyOSHGuY"
CHANNEL_ID = "@ytxsy963"
MODEL_NAME = "gemini-3.5-flash" 

client = genai.Client(api_key="AQ.Ab8RN6LxwegmOEj43GST_JZDKna0NpgsQSiWoKxx73lg9SnTpQ")
bot = Bot(token=BOT_TOKEN, request=HTTPXRequest(read_timeout=60.0))

def get_gold_price():
    try:
        ticker = yf.Ticker("GC=F")
        data = ticker.history(period="2d")
        return f"{data['Close'].iloc[-1]:.2f}" if not data.empty else "2350.00"
    except:
        return "2350.00"

# 1. تحديث كل 5 دقائق
async def task_5m_update():
    while True:
        price = get_gold_price()
        prompt = f"السعر: {price}. اكتب تحديثاً سريعاً (سطرين) عن حركة الشارت + نصيحة تداول ذهب قصيرة."
        res = client.models.generate_content(model=MODEL_NAME, contents=prompt)
        await bot.send_message(CHANNEL_ID, f"📈 تحديث سريع:\n{res.text}")
        await asyncio.sleep(300)

# 2. مهمة السؤال والجواب
async def task_q_a():
    while True:
        q = client.models.generate_content(model=MODEL_NAME, contents="أعطني سؤالاً تعليمياً قصيراً عن التداول.")
        await bot.send_message(CHANNEL_ID, f"💡 سؤال:\n{q.text}")
        await asyncio.sleep(3600) # انتظار ساعة
        a = client.models.generate_content(model=MODEL_NAME, contents="أعطني جواب السؤال السابق.")
        await bot.send_message(CHANNEL_ID, f"✅ الجواب:\n{a.text}")
        await asyncio.sleep(3600)

# 3. التحليل اليومي (الساعة 1 ظهراً)
async def task_daily_report():
    while True:
        now = datetime.now()
        # نتحقق إذا كانت الساعة 13:00 (1 ظهراً)
        if now.hour == 13 and now.minute == 0:
            price = get_gold_price()
            prompt = f"السعر الحالي: {price}. اكتب تقرير ذهب يومي مفصل (ملخص، تحليل فني، سيناريوهات)."
            res = client.models.generate_content(model=MODEL_NAME, contents=prompt)
            await bot.send_message(CHANNEL_ID, f"📊 التقرير اليومي الشامل:\n{res.text}")
            await asyncio.sleep(60) # ننتظر دقيقة حتى لا يكرر الإرسال في نفس الدقيقة
        await asyncio.sleep(30) # فحص الوقت كل 30 ثانية

async def main():
    print("🚀 بوت YTX المتقدم يعمل الآن...")
    await asyncio.gather(task_5m_update(), task_q_a(), task_daily_report())

if __name__ == "__main__":
    asyncio.run(main())
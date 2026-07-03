from flask import Flask, request, abort
import hmac
import hashlib
import json
import datetime as dt

# يتم استيراد الإعدادات من الملف الأول
try:
    from subscription_bot import extend_subscription, bot, NOWPAYMENTS_API_KEY_PRIVATE, WEBHOOK_URL_BASE
except ImportError:
    print("خطأ: لم يتم العثور على ملف subscription_bot.py. تأكد من وجوده في نفس المجلد.")
    exit()

# ==========================
# 🚨 1. الإعدادات والثوابت (تم إدخال المفاتيح)
# ==========================
IPN_SECRET = "Er9ykZxyWPrnl8ZuHkJtoG+I4P/8ggPj" 
PAYMENT_STATUS_SUCCESS = "finished" 

app = Flask(__name__)

# ==========================
# 2. وظيفة التحقق من التوقيع (الأمان)
# ==========================
def verify_ipn_signature(data, signature):
    """التحقق من أن الإشعار حقيقي وصادر من NowPayments باستخدام IPN Secret."""
    
    signed_data = hmac.new(
        IPN_SECRET.encode('utf-8'),
        msg=data,
        digestmod=hashlib.sha512
    ).hexdigest()
    
    return signed_data == signature

# ==========================
# 3. معالج الـ Webhook (الرابط: /webhook/nowpayments)
# ==========================
@app.route('/webhook/nowpayments', methods=['POST'])
def nowpayments_webhook():
    # 1. التحقق من التوقيع الأمني
    signature = request.headers.get('x-processing-signature')
    if not signature:
        print("❌ Webhook: توقيع مفقود.")
        abort(403) 
    
    data_bytes = request.get_data()
    
    if not verify_ipn_signature(data_bytes, signature):
        print("❌ Webhook: فشل التحقق من التوقيع (IPN Secret خاطئ أو الدفعة غير أصلية).")
        abort(403) 
        
    # 2. قراءة بيانات الدفع
    try:
        ipn_data = json.loads(data_bytes)
    except json.JSONDecodeError:
        print("❌ Webhook: خطأ في قراءة JSON.")
        abort(400) 

    payment_status = ipn_data.get('payment_status')
    order_id = ipn_data.get('order_id')
    
    # 3. معالجة الدفع الناجح
    if payment_status == PAYMENT_STATUS_SUCCESS and order_id and order_id.isdigit():
        user_id = int(order_id)
        
        # تفعيل الاشتراك لمدة 30 يوم
        new_expiry = extend_subscription(user_id, days=30)
        
        # إرسال تأكيد للمستخدم عبر التلغرام
        try:
            bot.send_message(user_id, 
                             f"🥳 *تم تأكيد دفعك بنجاح!* (NowPayments)\n"
                             f"تم تفعيل اشتراكك لمدة 30 يوماً. تاريخ الانتهاء: {new_expiry.strftime('%Y-%m-%d')}",
                             parse_mode="Markdown")
            print(f"✅ Webhook: تم تفعيل اشتراك المستخدم {user_id}")
        except Exception as e:
            print(f"❌ Webhook: فشل إرسال تأكيد للمستخدم {user_id}: {e}")
            
        return 'OK', 200 

    return 'ignored', 200

# ==========================
# 4. تشغيل السيرفر
# ==========================
if __name__ == '__main__':
    print("🌐 خادم Webhook بدأ بالعمل على المنفذ 5000...")
    app.run(host='0.0.0.0', port=5000)
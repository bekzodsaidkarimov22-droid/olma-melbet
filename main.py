import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton, InputMediaPhoto
import random
from collections import defaultdict
import sqlite3

# Bot token va admin ID
BOT_TOKEN = "8325871043:AAFZ_07cx0JxvbPnezr7KqhgHJLqF4qx5Xs"
ADMIN_ID = 7584639843
CHANNEL_ID = -1002649186525
PRIVATE_CHANNEL_LINK = "https://t.me/+M3flFdj2UfM0OWNi"  # private invite link

bot = telebot.TeleBot(BOT_TOKEN)

# ==== DB tayyorlash ====
conn = sqlite3.connect("soft.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    first_name TEXT,
    username TEXT
)
""")
conn.commit()

# Faqat Linebet rasmlari
kantora_images = {
    "Linebet": ["melbet1.jpg", "melbet2.jpg"]
}

# Random signal rasmlar
signal_images = ["rasm1.jpg", "rasm2.jpg", "rasm3.jpg", "rasm4.jpg", "rasm5.jpg"]

user_choices = {}
waiting_for_photos = set()

# ==== Kantora tanlash menyusi ====
def show_kantora_menu(chat_id):
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("🟢 MELBET", callback_data="kantora_Linebet"))
    bot.send_message(chat_id, "✅ Obuna tasdiqlandi!\n\nQuyidagi kantorani tanlang:", reply_markup=markup)

# ==== START komandasi ====
@bot.message_handler(commands=['start'])
def start_message(message):
    user_id = message.from_user.id

    if user_id == 7990679840:
        bot.send_message(
            message.chat.id,
            "🚫 Siz botdan foydalana olmaysiz (bloklangansiz)."
        )
        return

    cursor.execute(
        "INSERT OR IGNORE INTO users VALUES (?, ?, ?)",
        (user_id, message.from_user.first_name, message.from_user.username)
    )
    conn.commit()

    try:
        status = bot.get_chat_member(CHANNEL_ID, user_id).status

        if status in ["member", "administrator", "creator"]:
            show_kantora_menu(message.chat.id)
        else:
            markup = InlineKeyboardMarkup()
            markup.add(
                InlineKeyboardButton("📢 Kanal", url=PRIVATE_CHANNEL_LINK),
                InlineKeyboardButton("✅ Obunani tasdiqlash", callback_data="check_sub")
            )
            bot.send_message(
                message.chat.id,
                "🚫 Kanalga obuna bo‘ling va tasdiqlang.",
                reply_markup=markup
            )
    except Exception as e:
        bot.send_message(
            message.chat.id,
            "❌ Kanal topilmadi yoki bot kanalga admin emas!"
        )


# ================= OBUNA TEKSHIRISH =================
@bot.callback_query_handler(func=lambda call: call.data == "check_sub")
def check_subscription(call):
    try:
        status = bot.get_chat_member(CHANNEL_ID, call.from_user.id).status

        if status in ["member", "administrator", "creator"]:
            bot.delete_message(call.message.chat.id, call.message.message_id)
            show_kantora_menu(call.message.chat.id)
        else:
            bot.answer_callback_query(
                call.id,
                "❌ Avval kanalga obuna bo‘ling!",
                show_alert=True
            )
    except Exception as e:
        bot.answer_callback_query(
            call.id,
            "❌ Bot kanalga admin emas yoki xatolik!",
            show_alert=True
        )

# ==== Kantora (faqat Linebet) ====
kantora_links = {
    "Linebet": "https://t.me/SOFT_BONUS/6"
}

@bot.callback_query_handler(func=lambda call: call.data.startswith("kantora_"))
def send_kantora(call):
    # Bloklangan foydalanuvchini tekshirish
    if call.from_user.id == 7990679840:
        bot.send_message(call.message.chat.id, "🚫 Siz botdan foydalana olmaysiz (bloklangansiz).")
        return

    kantora = call.data.split("_")[1]
    user_choices[call.from_user.id] = kantora
    imgs = kantora_images[kantora]

    caption = (
        f"<b>MELBET</b> platformasida ‘<b>Apple Of Fortune</b>’ uchun signal olish uchun quyidagilarni bajaring:\n\n"
        "━━━━━━━━━━━━━━━\n"
        "<b>1.</b> Quyidagi <b>havola</b> orqali <b>ro‘yxatdan o‘ting</b> 👇\n\n"
        "<b>2.</b> PROMOKOD: <code>SFOT</code> — ni kiriting 🎯\n\n"
        "<b>3.</b> Minimal depozit: <b>10 000 so‘m</b> 💰\n"
        "━━━━━━━━━━━━━━━\n\n"
        "📸 <b>Eslatma:</b> Iltimos, 2 ta rasmni (ro‘yxatdan o‘tganingiz va promo kod kiritilganini tasdiqlovchi) yuboring 📤"
    )

    media = [
        InputMediaPhoto(open(imgs[0], "rb"), caption=caption, parse_mode="HTML"),
        InputMediaPhoto(open(imgs[1], "rb"))
    ]
    bot.send_media_group(call.message.chat.id, media)

    link = kantora_links[kantora]
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("🔗 Ro‘yxatdan o‘tish", url=link))

    bot.send_message(
        call.message.chat.id,
        "👇 <b>Quyidagi havola orqali ro‘yxatdan o‘ting va 2 ta rasmni yuboring!</b>",
        parse_mode="HTML",
        reply_markup=markup
    )

    waiting_for_photos.add(call.from_user.id)


# ==== Rasm yuborish ====
user_photos = defaultdict(list)

@bot.message_handler(content_types=['photo'])
def handle_photos(message):
    if message.from_user.id == 7990679840:
        bot.send_message(message.chat.id, "🚫 Siz botdan foydalana olmaysiz (bloklangansiz).")
        return

    if message.from_user.id in waiting_for_photos:
        kantora = user_choices.get(message.from_user.id, "Linebet")
        user_photos[message.from_user.id].append(message.photo[-1].file_id)

        if len(user_photos[message.from_user.id]) == 2:
            bot.send_message(message.chat.id,
                             "✅ Tekshiruv boshlandi.\n⏳ Jarayon 5 daqiqadan 24 soatgacha davom etadi.")

            caption = (
                f"📩 Yangi foydalanuvchi rasm yubordi!\n\n"
                f"👤 User: @{message.from_user.username}\n"
                f"🆔 ID: {message.from_user.id}\n"
                f"🏢 Kantora: MELBET\n\n"
                f"👇 Quyida tugmalardan birini tanlang:"
            )

            media = [
                InputMediaPhoto(user_photos[message.from_user.id][0]),
                InputMediaPhoto(user_photos[message.from_user.id][1], caption=caption)
            ]
            bot.send_media_group(ADMIN_ID, media)

            markup = InlineKeyboardMarkup()
            markup.row(
                InlineKeyboardButton("✅ Tasdiqlash", callback_data=f"approve_{message.from_user.id}"),
                InlineKeyboardButton("❌ Bekor qilish", callback_data=f"cancel_{message.from_user.id}")
            )
            bot.send_message(ADMIN_ID, "👇 Amaliyotni tanlang:", reply_markup=markup)
            user_photos[message.from_user.id].clear()

# ==== Admin tasdiqlaydi ====
@bot.callback_query_handler(func=lambda call: call.data.startswith("approve_"))
def approve_user(call):
    user_id = int(call.data.split("_")[1])
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(KeyboardButton("📡 Signal olish"))
    bot.send_message(user_id, "✅ Tasdiqlandi! Endi signal olishingiz mumkin:", reply_markup=markup)
    bot.answer_callback_query(call.id, "✅ Foydalanuvchi tasdiqlandi!")

# ==== Admin bekor qiladi ====
@bot.callback_query_handler(func=lambda call: call.data.startswith("cancel_"))
def cancel_user(call):
    user_id = int(call.data.split("_")[1])
    bot.send_message(user_id, "❌ So‘rovingiz bekor qilindi.")
    bot.answer_callback_query(call.id, "❌ So‘rov bekor qilindi!")

# ==== Signal ====


@bot.message_handler(func=lambda msg: msg.text == "📡 Signal olish")
def send_signal(message):
    if message.from_user.id == 7990679840:
        bot.send_message(message.chat.id, "🚫 Siz botdan foydalana olmaysiz (bloklangansiz).")
        return

    img = random.choice(signal_images)
    caption = (
        "📡 <b>Signal:</b> Ko‘rsatilgan qatorni tanlang!\n"
        "━━━━━━━━━━━━━━━━━━━\n"
        "🤖 <b>Diqqat e’tiborli bo‘ling!</b>\n"
        "Bizning <b>APK</b> dan foydalanmasangiz, ushbu signal sizda ishlamaydi ⚠️\n\n"
        "📱 <b>Bizning APK kanal:</b>\n"
        "<a href='https://t.me/SOFT_BONUS'>@SOFT_BONUS</a>"
    )

    with open(img, "rb") as photo:
        bot.send_photo(message.chat.id, photo, caption=caption, parse_mode="HTML")

# ==== Admin panel ====
@bot.message_handler(commands=['admin'])
def admin_panel(message):
    if message.from_user.id == ADMIN_ID:
        markup = ReplyKeyboardMarkup(resize_keyboard=True)
        markup.row("📊 Statistika", "✉️ Habar yuborish")
        markup.add("❌ Chiqish")
        bot.send_message(message.chat.id, "🔐 Admin panelga xush kelibsiz!", reply_markup=markup)

# ==== Statistika ====
@bot.message_handler(func=lambda msg: msg.text == "📊 Statistika" and msg.from_user.id == ADMIN_ID)
def show_stats(message):
    cursor.execute("SELECT user_id FROM users")
    users = cursor.fetchall()
    total = len(users)
    bot.send_message(message.chat.id, f"📊 Umumiy foydalanuvchilar: {total}")

# ==== Xabar yuborish ====
broadcast_mode = {}

@bot.message_handler(func=lambda msg: msg.text == "✉️ Habar yuborish" and msg.from_user.id == ADMIN_ID)
def enable_broadcast(message):
    broadcast_mode[message.from_user.id] = True
    bot.send_message(message.chat.id, "✉️ Xabarni yuboring (matn, rasm, video...)")

@bot.message_handler(content_types=['text', 'photo', 'video', 'voice', 'animation', 'document'])
def broadcast_message(message):
    if message.from_user.id == ADMIN_ID and broadcast_mode.get(message.from_user.id):
        cursor.execute("SELECT user_id FROM users")
        users = cursor.fetchall()
        sent, failed = 0, 0
        for (user_id,) in users:
            try:
                if message.content_type == "text":
                    bot.send_message(user_id, message.text)
                elif message.content_type == "photo":
                    bot.send_photo(user_id, message.photo[-1].file_id, caption=message.caption or "")
                elif message.content_type == "video":
                    bot.send_video(user_id, message.video.file_id, caption=message.caption or "")
                elif message.content_type == "voice":
                    bot.send_voice(user_id, message.voice.file_id)
                elif message.content_type == "animation":
                    bot.send_animation(user_id, message.animation.file_id)
                elif message.content_type == "document":
                    bot.send_document(user_id, message.document.file_id)
                sent += 1
            except:
                failed += 1
        broadcast_mode[message.from_user.id] = False
        bot.send_message(message.chat.id, f"✅ Yuborildi: {sent}\n❌ Yetib bormadi: {failed}")

print("🤖 Bot ishga tushdi...")
bot.infinity_polling()





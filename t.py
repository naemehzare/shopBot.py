import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import random
import requests  # برای دانلود عکس پروفایل (می‌توان از bot.download_file هم استفاده کرد)

# توصیه امنیتی: توکن را از متغیر محیطی بخوانید و این مقدار را در کد ننویسید
# مثال: TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TOKEN = "YOUR_BOT_TOKEN"
bot = telebot.TeleBot(TOKEN, parse_mode="HTML")

user_data = {}
awaiting_name = set()
awaiting_memory = set()

# 📌 ارسال منوی اصلی
def send_main_menu(chat_id):
    name = user_data.get(chat_id, {}).get('name', 'بازیکن')
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("🎮 سنگ‌کاغذ‌قیچی", callback_data="rps"),
        InlineKeyboardButton("🔢 حدس عدد", callback_data="guess"),
        InlineKeyboardButton("📜 تاریخچه بازی‌ها", callback_data="history"),
        InlineKeyboardButton("ℹ️ درباره ما", callback_data="about"),
        InlineKeyboardButton("✍️ نوشتن خاطره", callback_data="write_memory"),
        InlineKeyboardButton("💾 مشاهده خاطرات", callback_data="show_memory"),
        InlineKeyboardButton("👤 پروفایل کاربری", callback_data="profile")
    )
    bot.send_message(chat_id, f"{name} عزیز، یکی از گزینه‌ها رو انتخاب کن:", reply_markup=markup)

# ▶️ شروع ربات
@bot.message_handler(commands=['start'])
def start_game(message):
    chat_id = message.chat.id
    username = message.from_user.username or ""
    awaiting_name.add(chat_id)

    # پاک‌سازی وضعیت‌های قبلی
    if chat_id in user_data and 'target' in user_data[chat_id]:
        user_data[chat_id].pop('target', None)
        user_data[chat_id]['guess_attempts'] = 0
    awaiting_memory.discard(chat_id)

    bot.send_message(chat_id,
                     f"به ربات بازی و سرگرمی خوش آمدی 🎊\n"
                     f"{('@'+username) if username else 'دوست'} عزیز! لطفاً نام خودت رو وارد کن:")

# 📝 دریافت اسم
@bot.message_handler(func=lambda m: m.chat.id in awaiting_name)
def get_name(message):
    chat_id = message.chat.id
    name = (message.text or "").strip() or "بازیکن"
    user_data[chat_id] = {
        'name': name,
        'score': {'rps': 0, 'guess': 0},
        'history': [],
        'memories': [],
        'rps_round': 0,
        'rps_user_score': 0,
        'rps_bot_score': 0,
        'guess_attempts': 0
    }
    awaiting_name.discard(chat_id)
    send_main_menu(chat_id)

# 👤 نمایش پروفایل کاربری
def send_user_profile(chat_id):
    user = bot.get_chat(chat_id)  # اطلاعات کاربر از تلگرام
    tg_name = f"{user.first_name or ''} {user.last_name or ''}".strip() or "—"
    username = f"@{user.username}" if getattr(user, "username", None) else "—"

    # اگر کاربر نامی در ابتدای ربات وارد کرده باشد:
    display_name = user_data.get(chat_id, {}).get('name', tg_name)

    score_rps = user_data.get(chat_id, {}).get('score', {}).get('rps', 0)
    score_guess = user_data.get(chat_id, {}).get('score', {}).get('guess', 0)

    caption = (
        f"👤 <b>پروفایل شما</b>\n"
        f"نام نمایشی: <b>{display_name}</b>\n"
        f"نام تلگرام: {tg_name}\n"
        f"نام کاربری: {username}\n"
        f"امتیاز سنگ‌کاغذ‌قیچی: <b>{score_rps}</b>\n"
        f"امتیاز حدس عدد: <b>{score_guess}</b>"
    )

    try:
        photos = bot.get_user_profile_photos(chat_id, limit=1)
        if photos.total_count > 0:
            file_id = photos.photos[0][0].file_id
            file_info = bot.get_file(file_id)
            # روش ۱: دانلود با requests
            url = f"https://api.telegram.org/file/bot{TOKEN}/{file_info.file_path}"
            photo_bytes = requests.get(url, timeout=10).content
            bot.send_photo(chat_id, photo=photo_bytes, caption=caption)
        else:
            bot.send_message(chat_id, caption)
    except Exception:
        # اگر دریافت عکس خطا داد، فقط متن بفرست
        bot.send_message(chat_id, caption)

# 🧭 هندلر دکمه‌ها
@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    chat_id = call.message.chat.id

    if chat_id not in user_data:
        bot.send_message(chat_id, "❗ لطفاً اول با /start اسم خود را وارد کن.")
        return

    data = call.data

    if data == "rps":
        user_data[chat_id].update({'rps_round': 0, 'rps_user_score': 0, 'rps_bot_score': 0})
        send_rps_options(chat_id, 1)

    elif data == "guess":
        user_data[chat_id]['target'] = random.randint(1, 100)
        user_data[chat_id]['guess_attempts'] = 0
        bot.send_message(chat_id, "یک عدد بین ۱ تا ۱۰۰ حدس بزن! (حداکثر ۵ تلاش)")

    elif data in ["rock", "paper", "scissors"]:
        handle_rps_turn(chat_id, data)

    elif data == "history":
        history = user_data[chat_id].get('history', [])
        text = "\n".join(history) if history else "هنوز بازی نکردی!"
        bot.send_message(chat_id, f"📜 تاریخچه بازی‌ها:\n{text}")
        send_main_menu(chat_id)

    elif data == "about":
        bot.send_message(chat_id, "ساخته شده توسط گروه X 😄")
        send_main_menu(chat_id)

    elif data == "write_memory":
        awaiting_memory.add(chat_id)
        bot.send_message(chat_id, "✍️ خاطره‌ات رو بنویس:")

    elif data == "show_memory":
        memories = user_data[chat_id].get('memories', [])
        text = "\n\n".join(memories) if memories else "خاطره‌ای ثبت نشده."
        bot.send_message(chat_id, f"💾 خاطرات ذخیره‌شده:\n{text}")
        send_main_menu(chat_id)

    elif data == "profile":
        send_user_profile(chat_id)
        send_main_menu(chat_id)

# 🎮 سنگ‌کاغذ‌قیچی
def send_rps_options(chat_id, round_num):
    markup = InlineKeyboardMarkup(row_width=3)
    markup.add(
        InlineKeyboardButton("🪨 سنگ", callback_data="rock"),
        InlineKeyboardButton("📄 کاغذ", callback_data="paper"),
        InlineKeyboardButton("✂️ قیچی", callback_data="scissors")
    )
    bot.send_message(chat_id, f"دور {round_num} از ۳ - انتخاب کن:", reply_markup=markup)

def get_rps_result(user_choice, bot_choice):
    if user_choice == bot_choice:
        return "مساوی!"
    wins = {'rock': 'scissors', 'scissors': 'paper', 'paper': 'rock'}
    return "بردی!" if wins[user_choice] == bot_choice else "باختی!"

def handle_rps_turn(chat_id, user_choice):
    bot_choice = random.choice(["rock", "paper", "scissors"])
    result = get_rps_result(user_choice, bot_choice)

    user_data[chat_id]['rps_round'] += 1
    round_num = user_data[chat_id]['rps_round']

    if result == "بردی!":
        user_data[chat_id]['rps_user_score'] += 1
    elif result == "باختی!":
        user_data[chat_id]['rps_bot_score'] += 1

    # ثبت تاریخچه هر دور
    user_data[chat_id]['history'].append(
        f"سنگ‌کاغذ‌قیچی دور {round_num}: {user_choice} vs {bot_choice} → {result}"
    )

    bot.send_message(
        chat_id,
        f"دور {round_num} از ۳\n"
        f"تو: {user_choice}\n"
        f"ربات: {bot_choice}\n"
        f"نتیجه: {result}\n"
        f"امتیاز تو: {user_data[chat_id]['rps_user_score']} | امتیاز ربات: {user_data[chat_id]['rps_bot_score']}"
    )

    if round_num < 3:
        send_rps_options(chat_id, round_num + 1)
    else:
        final_user = user_data[chat_id]['rps_user_score']
        final_bot = user_data[chat_id]['rps_bot_score']
        if final_user == final_bot:
            result_text = "مساوی شد!"
        elif final_user > final_bot:
            result_text = "بردی!"
        else:
            result_text = "باختی!"

        # ثبت امتیاز نهایی در امتیازات کلی
        user_data[chat_id]['score']['rps'] += final_user

        # تاریخچه نتیجه نهایی
        user_data[chat_id]['history'].append(
            f"نتیجه نهایی سنگ‌کاغذ‌قیچی: تو {final_user} - ربات {final_bot} → {result_text}"
        )

        bot.send_message(
            chat_id,
            f"🎮 بازی تمام شد!\nنتیجه نهایی: {result_text}\n"
            f"امتیاز نهایی این بازی → تو: {final_user} | ربات: {final_bot}"
        )
        send_main_menu(chat_id)

# 🔢 حدس عدد با محدودیت ۵ تلاش
@bot.message_handler(func=lambda m: (m.chat.id in user_data)
                                  and ('target' in user_data[m.chat.id])
                                  and (m.chat.id not in awaiting_memory)
                                  and (m.chat.id not in awaiting_name))
def guess_number(message):
    chat_id = message.chat.id
    text = (message.text or "").strip()

    try:
        guess = int(text)
    except ValueError:
        bot.reply_to(message, "لطفاً فقط یک عدد بین ۱ تا ۱۰۰ بفرست 🙂")
        return

    target = user_data[chat_id]['target']
    user_data[chat_id]['guess_attempts'] += 1

    if guess == target:
        bot.reply_to(message, "آفرین! درست حدس زدی 🎉")
        user_data[chat_id]['score']['guess'] += 1
        user_data[chat_id]['history'].append(f"حدس عدد: {guess} → درست بود ✅")
        bot.send_message(chat_id, f"🎯 امتیاز حدس عدد: {user_data[chat_id]['score']['guess']}")
        user_data[chat_id].pop('target', None)
        send_main_menu(chat_id)
    elif user_data[chat_id]['guess_attempts'] >= 5:
        bot.send_message(chat_id, f"❌ باختی! عدد درست: {target}")
        user_data[chat_id]['history'].append("حدس عدد: شکست بعد از ۵ تلاش")
        user_data[chat_id].pop('target', None)
        send_main_menu(chat_id)
    else:
        hint = "بیشتر حدس بزن!" if guess < target else "کمتر حدس بزن!"
        bot.reply_to(message, hint)

# 💾 ذخیره خاطره
@bot.message_handler(func=lambda m: m.chat.id in awaiting_memory)
def save_memory(message):
    chat_id = message.chat.id
    content = (message.text or "").strip()
    if content:
        if chat_id not in user_data:
            user_data[chat_id] = {
                'name': 'بازیکن',
                'score': {'rps': 0, 'guess': 0},
                'history': [],
                'memories': [],
                'rps_round': 0,
                'rps_user_score': 0,
                'rps_bot_score': 0,
                'guess_attempts': 0
            }
        user_data[chat_id].setdefault('memories', []).append(content)
        awaiting_memory.discard(chat_id)
        bot.reply_to(message, "✅ خاطره‌ات ذخیره شد.")
        send_main_menu(chat_id)
    else:
        bot.reply_to(message, "⚠️ متن خاطره خالیه! دوباره بنویس.")

# 🧯 هندلر پیش‌فرض
@bot.message_handler(func=lambda m: True)
def fallback(message):
    chat_id = message.chat.id
    if chat_id in awaiting_name:
        bot.reply_to(message, "لطفاً فقط اسم خودت رو وارد کن.")
        return
    if chat_id in awaiting_memory:
        bot.reply_to(message, "در حال نوشتن خاطره هستی. متنت رو بفرست ✍️")
        return
    if chat_id in user_data and 'target' in user_data[chat_id]:
        bot.reply_to(message, "در بازی حدس عددی. یک عدد بین ۱ تا ۱۰۰ بفرست 🔢")
        return
    if chat_id not in user_data:
        bot.reply_to(message, "برای شروع از /start استفاده کن.")
        return
    send_main_menu(chat_id)

# ✳️ دستور /profile
@bot.message_handler(commands=['profile'])
def profile_cmd(message):
    chat_id = message.chat.id
    if chat_id not in user_data:
        bot.reply_to(message, "برای شروع از /start استفاده کن.")
        return
    send_user_profile(chat_id)
    send_main_menu(chat_id)

# 🚀 اجرای ربات
if __name__ == "__main__":
    bot.infinity_polling(timeout=60, long_polling_timeout=60)
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import random
import requests  # برای دانلود عکس پروفایل (می‌توان از bot.download_file هم استفاده کرد)

# توصیه امنیتی: توکن را از متغیر محیطی بخوانید و این مقدار را در کد ننویسید
# مثال: TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TOKEN = "YOUR_BOT_TOKEN"
bot = telebot.TeleBot(TOKEN, parse_mode="HTML")

user_data = {}
awaiting_name = set()
awaiting_memory = set()

# 📌 ارسال منوی اصلی
def send_main_menu(chat_id):
    name = user_data.get(chat_id, {}).get('name', 'بازیکن')
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("🎮 سنگ‌کاغذ‌قیچی", callback_data="rps"),
        InlineKeyboardButton("🔢 حدس عدد", callback_data="guess"),
        InlineKeyboardButton("📜 تاریخچه بازی‌ها", callback_data="history"),
        InlineKeyboardButton("ℹ️ درباره ما", callback_data="about"),
        InlineKeyboardButton("✍️ نوشتن خاطره", callback_data="write_memory"),
        InlineKeyboardButton("💾 مشاهده خاطرات", callback_data="show_memory"),
        InlineKeyboardButton("👤 پروفایل کاربری", callback_data="profile")
    )
    bot.send_message(chat_id, f"{name} عزیز، یکی از گزینه‌ها رو انتخاب کن:", reply_markup=markup)

# ▶️ شروع ربات
@bot.message_handler(commands=['start'])
def start_game(message):
    chat_id = message.chat.id
    username = message.from_user.username or ""
    awaiting_name.add(chat_id)

    # پاک‌سازی وضعیت‌های قبلی
    if chat_id in user_data and 'target' in user_data[chat_id]:
        user_data[chat_id].pop('target', None)
        user_data[chat_id]['guess_attempts'] = 0
    awaiting_memory.discard(chat_id)

    bot.send_message(chat_id,
                     f"به ربات بازی و سرگرمی خوش آمدی 🎊\n"
                     f"{('@'+username) if username else 'دوست'} عزیز! لطفاً نام خودت رو وارد کن:")

# 📝 دریافت اسم
@bot.message_handler(func=lambda m: m.chat.id in awaiting_name)
def get_name(message):
    chat_id = message.chat.id
    name = (message.text or "").strip() or "بازیکن"
    user_data[chat_id] = {
        'name': name,
        'score': {'rps': 0, 'guess': 0},
        'history': [],
        'memories': [],
        'rps_round': 0,
        'rps_user_score': 0,
        'rps_bot_score': 0,
        'guess_attempts': 0
    }
    awaiting_name.discard(chat_id)
    send_main_menu(chat_id)

# 👤 نمایش پروفایل کاربری
def send_user_profile(chat_id):
    user = bot.get_chat(chat_id)  # اطلاعات کاربر از تلگرام
    tg_name = f"{user.first_name or ''} {user.last_name or ''}".strip() or "—"
    username = f"@{user.username}" if getattr(user, "username", None) else "—"

    # اگر کاربر نامی در ابتدای ربات وارد کرده باشد:
    display_name = user_data.get(chat_id, {}).get('name', tg_name)

    score_rps = user_data.get(chat_id, {}).get('score', {}).get('rps', 0)
    score_guess = user_data.get(chat_id, {}).get('score', {}).get('guess', 0)

    caption = (
        f"👤 <b>پروفایل شما</b>\n"
        f"نام نمایشی: <b>{display_name}</b>\n"
        f"نام تلگرام: {tg_name}\n"
        f"نام کاربری: {username}\n"
        f"امتیاز سنگ‌کاغذ‌قیچی: <b>{score_rps}</b>\n"
        f"امتیاز حدس عدد: <b>{score_guess}</b>"
    )

    try:
        photos = bot.get_user_profile_photos(chat_id, limit=1)
        if photos.total_count > 0:
            file_id = photos.photos[0][0].file_id
            file_info = bot.get_file(file_id)
            # روش ۱: دانلود با requests
            url = f"https://api.telegram.org/file/bot{TOKEN}/{file_info.file_path}"
            photo_bytes = requests.get(url, timeout=10).content
            bot.send_photo(chat_id, photo=photo_bytes, caption=caption)
        else:
            bot.send_message(chat_id, caption)
    except Exception:
        # اگر دریافت عکس خطا داد، فقط متن بفرست
        bot.send_message(chat_id, caption)

# 🧭 هندلر دکمه‌ها
@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    chat_id = call.message.chat.id

    if chat_id not in user_data:
        bot.send_message(chat_id, "❗ لطفاً اول با /start اسم خود را وارد کن.")
        return

    data = call.data

    if data == "rps":
        user_data[chat_id].update({'rps_round': 0, 'rps_user_score': 0, 'rps_bot_score': 0})
        send_rps_options(chat_id, 1)

    elif data == "guess":
        user_data[chat_id]['target'] = random.randint(1, 100)
        user_data[chat_id]['guess_attempts'] = 0
        bot.send_message(chat_id, "یک عدد بین ۱ تا ۱۰۰ حدس بزن! (حداکثر ۵ تلاش)")

    elif data in ["rock", "paper", "scissors"]:
        handle_rps_turn(chat_id, data)

    elif data == "history":
        history = user_data[chat_id].get('history', [])
        text = "\n".join(history) if history else "هنوز بازی نکردی!"
        bot.send_message(chat_id, f"📜 تاریخچه بازی‌ها:\n{text}")
        send_main_menu(chat_id)

    elif data == "about":
        bot.send_message(chat_id, "ساخته شده توسط گروه X 😄")
        send_main_menu(chat_id)

    elif data == "write_memory":
        awaiting_memory.add(chat_id)
        bot.send_message(chat_id, "✍️ خاطره‌ات رو بنویس:")

    elif data == "show_memory":
        memories = user_data[chat_id].get('memories', [])
        text = "\n\n".join(memories) if memories else "خاطره‌ای ثبت نشده."
        bot.send_message(chat_id, f"💾 خاطرات ذخیره‌شده:\n{text}")
        send_main_menu(chat_id)

    elif data == "profile":
        send_user_profile(chat_id)
        send_main_menu(chat_id)

# 🎮 سنگ‌کاغذ‌قیچی
def send_rps_options(chat_id, round_num):
    markup = InlineKeyboardMarkup(row_width=3)
    markup.add(
        InlineKeyboardButton("🪨 سنگ", callback_data="rock"),
        InlineKeyboardButton("📄 کاغذ", callback_data="paper"),
        InlineKeyboardButton("✂️ قیچی", callback_data="scissors")
    )
    bot.send_message(chat_id, f"دور {round_num} از ۳ - انتخاب کن:", reply_markup=markup)

def get_rps_result(user_choice, bot_choice):
    if user_choice == bot_choice:
        return "مساوی!"
    wins = {'rock': 'scissors', 'scissors': 'paper', 'paper': 'rock'}
    return "بردی!" if wins[user_choice] == bot_choice else "باختی!"

def handle_rps_turn(chat_id, user_choice):
    bot_choice = random.choice(["rock", "paper", "scissors"])
    result = get_rps_result(user_choice, bot_choice)

    user_data[chat_id]['rps_round'] += 1
    round_num = user_data[chat_id]['rps_round']

    if result == "بردی!":
        user_data[chat_id]['rps_user_score'] += 1
    elif result == "باختی!":
        user_data[chat_id]['rps_bot_score'] += 1

    # ثبت تاریخچه هر دور
    user_data[chat_id]['history'].append(
        f"سنگ‌کاغذ‌قیچی دور {round_num}: {user_choice} vs {bot_choice} → {result}"
    )

    bot.send_message(
        chat_id,
        f"دور {round_num} از ۳\n"
        f"تو: {user_choice}\n"
        f"ربات: {bot_choice}\n"
        f"نتیجه: {result}\n"
        f"امتیاز تو: {user_data[chat_id]['rps_user_score']} | امتیاز ربات: {user_data[chat_id]['rps_bot_score']}"
    )

    if round_num < 3:
        send_rps_options(chat_id, round_num + 1)
    else:
        final_user = user_data[chat_id]['rps_user_score']
        final_bot = user_data[chat_id]['rps_bot_score']
        if final_user == final_bot:
            result_text = "مساوی شد!"
        elif final_user > final_bot:
            result_text = "بردی!"
        else:
            result_text = "باختی!"

        # ثبت امتیاز نهایی در امتیازات کلی
        user_data[chat_id]['score']['rps'] += final_user

        # تاریخچه نتیجه نهایی
        user_data[chat_id]['history'].append(
            f"نتیجه نهایی سنگ‌کاغذ‌قیچی: تو {final_user} - ربات {final_bot} → {result_text}"
        )

        bot.send_message(
            chat_id,
            f"🎮 بازی تمام شد!\nنتیجه نهایی: {result_text}\n"
            f"امتیاز نهایی این بازی → تو: {final_user} | ربات: {final_bot}"
        )
        send_main_menu(chat_id)

# 🔢 حدس عدد با محدودیت ۵ تلاش
@bot.message_handler(func=lambda m: (m.chat.id in user_data)
                                  and ('target' in user_data[m.chat.id])
                                  and (m.chat.id not in awaiting_memory)
                                  and (m.chat.id not in awaiting_name))
def guess_number(message):
    chat_id = message.chat.id
    text = (message.text or "").strip()

    try:
        guess = int(text)
    except ValueError:
        bot.reply_to(message, "لطفاً فقط یک عدد بین ۱ تا ۱۰۰ بفرست 🙂")
        return

    target = user_data[chat_id]['target']
    user_data[chat_id]['guess_attempts'] += 1

    if guess == target:
        bot.reply_to(message, "آفرین! درست حدس زدی 🎉")
        user_data[chat_id]['score']['guess'] += 1
        user_data[chat_id]['history'].append(f"حدس عدد: {guess} → درست بود ✅")
        bot.send_message(chat_id, f"🎯 امتیاز حدس عدد: {user_data[chat_id]['score']['guess']}")
        user_data[chat_id].pop('target', None)
        send_main_menu(chat_id)
    elif user_data[chat_id]['guess_attempts'] >= 5:
        bot.send_message(chat_id, f"❌ باختی! عدد درست: {target}")
        user_data[chat_id]['history'].append("حدس عدد: شکست بعد از ۵ تلاش")
        user_data[chat_id].pop('target', None)
        send_main_menu(chat_id)
    else:
        hint = "بیشتر حدس بزن!" if guess < target else "کمتر حدس بزن!"
        bot.reply_to(message, hint)

# 💾 ذخیره خاطره
@bot.message_handler(func=lambda m: m.chat.id in awaiting_memory)
def save_memory(message):
    chat_id = message.chat.id
    content = (message.text or "").strip()
    if content:
        if chat_id not in user_data:
            user_data[chat_id] = {
                'name': 'بازیکن',
                'score': {'rps': 0, 'guess': 0},
                'history': [],
                'memories': [],
                'rps_round': 0,
                'rps_user_score': 0,
                'rps_bot_score': 0,
                'guess_attempts': 0
            }
        user_data[chat_id].setdefault('memories', []).append(content)
        awaiting_memory.discard(chat_id)
        bot.reply_to(message, "✅ خاطره‌ات ذخیره شد.")
        send_main_menu(chat_id)
    else:
        bot.reply_to(message, "⚠️ متن خاطره خالیه! دوباره بنویس.")

# 🧯 هندلر پیش‌فرض
@bot.message_handler(func=lambda m: True)
def fallback(message):
    chat_id = message.chat.id
    if chat_id in awaiting_name:
        bot.reply_to(message, "لطفاً فقط اسم خودت رو وارد کن.")
        return
    if chat_id in awaiting_memory:
        bot.reply_to(message, "در حال نوشتن خاطره هستی. متنت رو بفرست ✍️")
        return
    if chat_id in user_data and 'target' in user_data[chat_id]:
        bot.reply_to(message, "در بازی حدس عددی. یک عدد بین ۱ تا ۱۰۰ بفرست 🔢")
        return
    if chat_id not in user_data:
        bot.reply_to(message, "برای شروع از /start استفاده کن.")
        return
    send_main_menu(chat_id)

# ✳️ دستور /profile
@bot.message_handler(commands=['profile'])
def profile_cmd(message):
    chat_id = message.chat.id
    if chat_id not in user_data:
        bot.reply_to(message, "برای شروع از /start استفاده کن.")
        return
    send_user_profile(chat_id)
    send_main_menu(chat_id)

# 🚀 اجرای ربات
if __name__ == "__main__":
    bot.infinity_polling(timeout=60, long_polling_timeout=60)

# app.py
import os
import logging
from collections import defaultdict

from dotenv import load_dotenv
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

#___________________ تنظیمات ___________________
load_dotenv()
BOT_TOKEN = "8350123641:AAG5GacyNpth7WfDugg3t_GYKpGiBDCcsRA"
if not BOT_TOKEN:
    raise SystemExit("بات token تعریف نشده!")

telebot.logger.setLevel(logging.INFO)
logger = telebot.logger

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")

#__________________ داده‌ها _______________________
PRODUCTS = {
    1: {"name": "کتاب برنامه نویسی پایتون", "price": 250000, "desc": "از مقدماتی تا حرفه‌ای"},
    2: {"name": "دیبتگ دولوپری", "price": 120000, "desc": "عالی و مناسب هدیه"},
    3: {"name": "کیبورد مکانیکال", "price": 3_800_000, "desc": "RGB و سویچ آبی"},
}

CARTS = defaultdict(lambda: defaultdict(int))
ORDER_FLOW = {}

#___________________ توابع کمکی _______________________
def money(n: int) -> str:
    return f"{n:,} تومان"

def catalog_keyboard() -> InlineKeyboardMarkup:
    mkcatalog = InlineKeyboardMarkup(row_width=1)
    for pid, p in PRODUCTS.items():
        mkcatalog.add(InlineKeyboardButton(f"{p['name']} - {money(p['price'])}", callback_data=f"prod:{pid}"))
    mkcatalog.add(InlineKeyboardButton("مشاهده سبد خرید 🛒", callback_data="cart:view"))
    return mkcatalog

def product_keyboard(pid: int) -> InlineKeyboardMarkup:
    mkproduct = InlineKeyboardMarkup(row_width=1)
    mkproduct.add(InlineKeyboardButton("افزودن به سبد خرید ➕", callback_data=f"cart:add:{pid}"))
    mkproduct.add(InlineKeyboardButton("بازگشت به کاتالوگ ➡", callback_data="catalog"))
    return mkproduct

def cart_keyboard() -> InlineKeyboardMarkup:
    mkcart = InlineKeyboardMarkup(row_width=2)
    mkcart.add(
        InlineKeyboardButton("ثبت سفارش ✅", callback_data="checkout"),
        InlineKeyboardButton("خالی کردن سبد خرید 🗑", callback_data="cart:clear")
    )
    mkcart.add(InlineKeyboardButton("ادامه خرید 🛒", callback_data="catalog"))
    return mkcart

def build_cart_text(user_id: int) -> tuple[str, int]:
    items = CARTS[user_id]
    if not items:
        return "سبد خرید شما خالی است.", 0
    lines = ["سبد خرید شما:"]
    total = 0
    for pid, qty in items.items():
        product = PRODUCTS.get(pid)
        if not product:
            continue
        subtotal = product["price"] * qty
        total += subtotal
        lines.append(f"{product['name']} × {qty} = {money(subtotal)}")
    lines.append(f"\nجمع کل: {money(total)}")
    return "\n".join(lines), total

def main_menu_keyboar() -> InlineKeyboardMarkup:
    menu = InlineKeyboardMarkup(row_width=1)
    menu.add(InlineKeyboardButton("مشاهده کاتالوگ🖼", callback_data="catalog"))
    menu.add(InlineKeyboardButton("مشاهده سبد خرید🛒", callback_data="cart:view"))
    menu.add(InlineKeyboardButton("ثبت سفارش✅", callback_data="checkout"))
    menu.add(InlineKeyboardButton("درباره فروشگاهℹ", callback_data="about"))
    return menu

def step_keyboard(step: str) -> InlineKeyboardMarkup:
    befor = InlineKeyboardMarkup(row_width=1)
    if step == "phone":
        befor.add(InlineKeyboardMarkup("برگشت به نام➡", callback_data="back:name"))
    if step == "address":
        befor.add(InlineKeyboardMarkup("برگشت به شماره تلفن➡", callback_data="back:phone"))
        return befor

#------------------ هندلرها ----------------------
#دستور استارت
@bot.message_handler(commands=["start"])
def start_cmd(message):
    user = message.from_user
    logger.info(f"/start from {user.id} @{user.username}")
    bot.send_message(message.chat.id, "سلام! به فروشگاه خوش آمدید.\n از منوی زیر انتخاب کنید:",reply_markup=main_menu_keyboar())

#دستور کاتالوگ                 
@bot.message_handler(commands=["catalog"])
def catalog_cmd(message):
    bot.send_message(message.chat.id, "لیست محصولات:", reply_markup=catalog_keyboard())

#دستور کارت
@bot.message_handler(commands=["cart"])
def cart_cmd(message):
    text, _ = build_cart_text(message.from_user.id)
    bot.send_message(message.chat.id, text, reply_markup=cart_keyboard())


#--------------------کال بک کردن دکمه ها------------------
@bot.callback_query_handler(func=lambda c: True)
def callbacks(call):
    try:
        data = call.data or ""
        uid = call.from_user.id

        if data == "catalog":
            bot.edit_message_text("لیست محصولات:",
                                  chat_id=call.message.chat.id,
                                  message_id=call.message.message_id,
                                  reply_markup=catalog_keyboard())
            return bot.answer_callback_query(call.id)

        if data.startswith("prod:"):
            pid = int(data.split(":")[1])
            p = PRODUCTS.get(pid)
            if not p:
                return bot.answer_callback_query(call.id, "محصولی یافت نشد.")
            text = f"<b>{p['name']}</b>\nقیمت: {money(p['price'])}\n\n{p['desc']}"
            bot.edit_message_text(text,
                                  chat_id=call.message.chat.id,
                                  message_id=call.message.message_id,
                                  reply_markup=product_keyboard(pid))
            return bot.answer_callback_query(call.id)

        if data == "cart:view":
            text, _ = build_cart_text(uid)
            bot.edit_message_text(text,
                                  chat_id=call.message.chat.id,
                                  message_id=call.message.message_id,
                                  reply_markup=cart_keyboard())
            return bot.answer_callback_query(call.id)

        if data == "cart:clear":
            CARTS[uid].clear()
            text,_ = build_cart_text(uid)
            bot.edit_message_text(text,
                                  chat_id=call.message.chat.id,
                                  message_id=call.message.message_id,
                                  reply_markup=cart_keyboard())
            return bot.answer_callback_query(call.id, "سبد خالی شد.")

        if data.startswith("cart:add:"):
            pid = int(data.split(":")[2])
            CARTS[uid][pid] += 1
            return bot.answer_callback_query(call.id, "به سبد اضافه شد.")

        if data == "checkout":
            if not CARTS[uid]:
                return bot.answer_callback_query(call.id, "سبد شما خالی است.")
            ORDER_FLOW[uid] = {"step": "name", "order": {}}
            bot.answer_callback_query(call.id)
            bot.send_message(call.message.chat.id, "نام و نام خانوادگی گیرنده را وارد کنید:")
            return
        
        if data == "about":
            bot.edit_message_text(
                                    "فروشکاه تلگرامی ما ",
                                    "ارایه دهنده محصولات دیجیتال و اموزشی با بهترین کیفیت",
                                    "ارسال به سراسر کشور",
                                    chat_id=call.message.chat.id,
                                    message_id=call.message.message_id,
                                    reply_markup=main_menu_keyboar()
            )
            bot.answer_callback_query(call.id)

        elif data == "catalog":
            pass

        elif data == "cart:view":
            pass

        elif data == "checkout":
            pass            

    except Exception as e:
        logger.exception("Callback error: %s", e)
        bot.answer_callback_query(call.id, "خطایی رخ داد. دوباره تلاش کنید.")

#--------------------- مراحل ثبت سفارش ----------------------
@bot.message_handler(func=lambda m: True)
def order_steps(message):
    uid = message.from_user.id
    state = ORDER_FLOW.get(uid)

    if not state:
        return

    step = state.get("step")

    if step == "name":
        full_name = message.text.strip()
        if len(full_name) < 3:
            return bot.reply_to(message, "نام معتبر را وارد کنید (حداقل ۳ کاراکتر).")
        state["order"]["name"] = full_name
        state["step"] = "phone"
        return bot.reply_to(message, "شماره تماس را وارد کنید:", reply_markup= step_keyboard("phone"))

    if step == "phone":
        phone = message.text.strip().replace(" ", "")
        if not (phone.startswith("09") and 10 <= len(phone) <= 13):
            return bot.reply_to(message, "شماره تماس معتبر نیست. دوباره ارسال کنید.")
        state["order"]["phone"] = phone
        state["step"] = "address"
        return bot.reply_to(message, "آدرس دقیق پستی را وارد کنید:" , reply_markup= step_keyboard("address"))

    if step == "address":
        address = message.text.strip()
        if len(address) < 10:
            return bot.reply_to(message, "آدرس خیلی کوتاه است. لطفاً کامل‌تر وارد کنید.")
        state["order"]["address"] = address

        cart_text, total = build_cart_text(uid)
        summary = (
            "سفارش شما ثبت شد ✅\n\n"
            f"نام: {state['order']['name']}\n"
            f"تلفن: {state['order']['phone']}\n"
            f"آدرس: {state['order']['address']}\n\n"
            f"{cart_text}\n"
        )
        bot.reply_to(message, summary)
        ORDER_FLOW.pop(uid, None)
        CARTS[uid].clear()
        bot.send_message(message.chat.id, "برای ادامه خرید /catalog را بزنید.", reply_markup=catalog_keyboard())

#-------------------- اجرا ----------------------
if __name__ == "__main__":
    logger.info("Bot is running with polling...")
    bot.infinity_polling(skip_pending=True, timeout=20, long_polling_timeout=25)

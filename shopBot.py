
#app.py
import os
import json
import logging
from collections import defaultdict
from datetime import datetime
from dotenv import load_dotenv
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove

#___________________مدیریت فایل‌های JSON ___________________
def load_json(file_path):
    """لود کردن داده از فایل JSON"""
    if os.path.exists(file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_json(file_path, data):
    """ذخیره داده در فایل JSON"""
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def get_next_id(data_dict):
    """گرفتن آی‌دی بعدی"""
    if not data_dict:
        return 1
    try:
        numeric_keys = [int(k) for k in data_dict.keys() if k.isdigit()]
        return max(numeric_keys) + 1 if numeric_keys else 1
    
    except (ValueError, TypeError):
        return 1
    
# مسیر فایل‌ها
USERS_FILE = "users.json"
PRODUCTS_FILE = "products.json"
CARTS_FILE = "carts.json"
FAVORITES_FILE = "favorites.json"
#=================
WALLETS_FILE = "wallets.json"
DISCOUNT_CODES_FILE = "discount_codes.json"
TRANSACTIONS_FILE = "transactions.json"
RATINGS_FILE = "ratings.json"  # اضافه شود
USER_BEHAVIOR_FILE = "user_behavior.json"  # اضافه شود

# ==================== توابع مدیریت محصولات ====================
def add_product(product_data):
    """اضافه کردن محصول جدید"""
    products = load_json(PRODUCTS_FILE)
    new_id = get_next_id(products)
    
    product_data['id'] = new_id
    product_data['created_at'] = datetime.now().isoformat()
    product_data['updated_at'] = datetime.now().isoformat()
    product_data['is_active'] = True
    product_data['photo_url'] = product_data.get('photo_url', None)

    products[str(new_id)] = product_data
    save_json(PRODUCTS_FILE, products)
    return new_id

def get_product(product_id):
    """گرفتن محصول"""
    products = load_json(PRODUCTS_FILE)
    return products.get(str(product_id))

def get_all_products(active_only=True):
    """گرفتن تمام محصولات"""
    products = load_json(PRODUCTS_FILE)
    if active_only:
        return {pid: p for pid, p in products.items() if p.get('is_active', True)}
    return products

def update_product(product_id, **updates):
    """آپدیت محصول"""
    products = load_json(PRODUCTS_FILE)
    product_id_str = str(product_id)
    
    if product_id_str in products:
        products[product_id_str].update(updates)
        products[product_id_str]['updated_at'] = datetime.now().isoformat()
        save_json(PRODUCTS_FILE, products)
        return True
    return False

def delete_product(product_id):
    """حذف محصول (غیرفعال کردن)"""
    product_id_str = str(product_id)
    return update_product(product_id_str, is_active=False)

# ==================== پایان توابع محصولات ====================

# ==================== توابع مدیریت کاربران ====================
def save_user(user_data):
    """ذخیره کاربر در فایل"""
    users = load_json(USERS_FILE)
    user_id = str(user_data['user_id'])
    
    if user_id not in users:
        user_data['created_at'] = datetime.now().isoformat()
        user_data['updated_at'] = datetime.now().isoformat()
        user_data['profile_complete'] = False
    else:
        user_data['updated_at'] = datetime.now().isoformat()
    
    users[user_id] = user_data
    save_json(USERS_FILE, users)

def get_user(user_id):
    """گرفتن اطلاعات کاربر"""
    users = load_json(USERS_FILE)
    return users.get(str(user_id))

def get_all_users():
    """گرفتن تمام کاربران"""
    return load_json(USERS_FILE)

def update_user_profile(user_id, **updates):
    """آپدیت پروفایل کاربر"""
    users = load_json(USERS_FILE)
    user_id_str = str(user_id)
    
    if user_id_str in users:
        users[user_id_str].update(updates)
        users[user_id_str]['updated_at'] = datetime.now().isoformat()
        
        # بررسی آیا پروفایل کامل شده
        required_fields = ['phone', 'address', 'postal_code']
        if all(users[user_id_str].get(field) for field in required_fields):
            users[user_id_str]['profile_complete'] = True
        
        save_json(USERS_FILE, users)
        return True
    return False

def get_users_count():
    """تعداد کل کاربران"""
    users = load_json(USERS_FILE)
    return len(users)

def get_completed_profiles_count():
    """تعداد کاربران با پروفایل کامل"""
    users = load_json(USERS_FILE)
    return sum(1 for user in users.values() if user.get('profile_complete'))

# ==================== پایان توابع کاربران ====================

# ==================== توابع مدیریت سبد خرید ====================
def add_to_cart(user_id, product_id, quantity=1):
    """اضافه کردن به سبد خرید"""
    carts = load_json(CARTS_FILE)
    user_id_str = str(user_id)
    
    if user_id_str not in carts:
        carts[user_id_str] = {}
    
    if str(product_id) in carts[user_id_str]:
        carts[user_id_str][str(product_id)] += quantity
    else:
        carts[user_id_str][str(product_id)] = quantity
    
    save_json(CARTS_FILE, carts)

def get_cart(user_id):
    """گرفتن سبد خرید کاربر"""
    carts = load_json(CARTS_FILE)
    return carts.get(str(user_id), {})

def remove_from_cart(user_id, product_id):
    """حذف از سبد خرید"""
    carts = load_json(CARTS_FILE)
    user_id_str = str(user_id)
    
    if user_id_str in carts and str(product_id) in carts[user_id_str]:
        del carts[user_id_str][str(product_id)]
        save_json(CARTS_FILE, carts)
        return True
    return False

def clear_cart(user_id):
    """خالی کردن سبد خرید"""
    carts = load_json(CARTS_FILE)
    user_id_str = str(user_id)
    
    if user_id_str in carts:
        carts[user_id_str] = {}
        save_json(CARTS_FILE, carts)
        return True
    return False
# ==================== پایان توابع سبد خرید ====================

# ==================== توابع جستجو ====================
def search_products(query: str, search_by: str = "name") -> dict:
    """جستجوی محصولات بر اساس نام یا کد"""
    products = get_all_products()
    results = {}
    
    query = query.lower().strip()
    
    for pid, product in products.items():
        if search_by == "name":
            # جستجو در نام محصول
            product_name = product.get('name', '').lower()
            if query in product_name:
                results[pid] = product
        elif search_by == "code":
            # جستجو در کد محصول
            product_code = product.get('code', '').lower()
            if query in product_code:
                results[pid] = product
        elif search_by == "both":
            # جستجو در هر دو
            product_name = product.get('name', '').lower()
            product_code = product.get('code', '').lower()
            if query in product_name or query in product_code:
                results[pid] = product
    
    return results

def search_keyboard() -> InlineKeyboardMarkup:
    """کیبورد بخش جستجو"""
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("🔍 جستجو بر اساس نام", callback_data="search:by_name"),
        InlineKeyboardButton("🔢 جستجو بر اساس کد", callback_data="search:by_code")
    )
    keyboard.add(
        InlineKeyboardButton("🎯 جستجوی پیشرفته", callback_data="search:advanced"),
        InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")
    )
    return keyboard

def search_results_keyboard(results: dict, page: int = 0, results_per_page: int = 5) -> InlineKeyboardMarkup:
    """کیبورد نتایج جستجو با صفحه‌بندی"""
    keyboard = InlineKeyboardMarkup(row_width=1)
    
    # تبدیل دیکشنری به لیست برای صفحه‌بندی
    results_list = list(results.items())
    start_idx = page * results_per_page
    end_idx = start_idx + results_per_page
    
    # نمایش محصولات صفحه جاری
    for pid, product in results_list[start_idx:end_idx]:
        keyboard.add(InlineKeyboardButton(
            f"{product['name']} - {money(product['price'])}",
            callback_data=f"prod:{pid}"
        ))
    
    # دکمه‌های صفحه‌بندی
    navigation_buttons = []
    if page > 0:
        navigation_buttons.append(InlineKeyboardButton("⬅️ صفحه قبلی", callback_data=f"search:page:{page-1}"))
    if end_idx < len(results_list):
        navigation_buttons.append(InlineKeyboardButton("صفحه بعدی ➡️", callback_data=f"search:page:{page+1}"))
    
    if navigation_buttons:
        keyboard.row(*navigation_buttons)
    
    keyboard.add(InlineKeyboardButton("🔍 جستجوی مجدد", callback_data="search:start"))
    keyboard.add(InlineKeyboardButton("🔙 بازگشت به منو", callback_data="main_menu"))
    
    return keyboard

# ==================== توابع مدیریت علاقه‌مندی‌ها ====================
def add_to_favorites(user_id, product_id):
    """اضافه کردن به علاقه‌مندی‌ها"""
    favorites = load_json(FAVORITES_FILE)
    user_id_str = str(user_id)
    
    if user_id_str not in favorites:
        favorites[user_id_str] = []
    
    if product_id not in favorites[user_id_str]:
        favorites[user_id_str].append(product_id)
        save_json(FAVORITES_FILE, favorites)
        return True
    return False

def remove_from_favorites(user_id, product_id):
    """حذف از علاقه‌مندی‌ها"""
    favorites = load_json(FAVORITES_FILE)
    user_id_str = str(user_id)
    
    if user_id_str in favorites and product_id in favorites[user_id_str]:
        favorites[user_id_str].remove(product_id)
        save_json(FAVORITES_FILE, favorites)
        return True
    return False

def get_favorites(user_id):
    """گرفتن علاقه‌مندی‌های کاربر"""
    favorites = load_json(FAVORITES_FILE)
    return favorites.get(str(user_id), [])

def is_favorite(user_id, product_id):
    """بررسی آیا محصول مورد علاقه است"""
    favorites = load_json(FAVORITES_FILE)
    user_id_str = str(user_id)
    return user_id_str in favorites and product_id in favorites[user_id_str]
# ==================== پایان توابع علاقه‌مندی‌ها ====================

# ==================== توابع مدیریت کیف پول ====================
def init_wallet(user_id):
    """ایجاد کیف پول برای کاربر جدید"""
    wallets = load_json(WALLETS_FILE)
    user_id_str = str(user_id)
    
    if user_id_str not in wallets:
        wallets[user_id_str] = {
            'balance': 0,
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat()
        }
        save_json(WALLETS_FILE, wallets)

def get_wallet(user_id):
    """گرفتن اطلاعات کیف پول"""
    wallets = load_json(WALLETS_FILE)
    return wallets.get(str(user_id), {'balance': 0})

def update_balance(user_id, amount, transaction_type="deposit", description=""):
    """آپدیت موجودی و ثبت تراکنش"""
    wallets = load_json(WALLETS_FILE)
    transactions = load_json(TRANSACTIONS_FILE)
    user_id_str = str(user_id)
    
    # ایجاد کیف پول اگر وجود ندارد
    if user_id_str not in wallets:
        init_wallet(user_id)
    
    # آپدیت موجودی
    wallets[user_id_str]['balance'] += amount
    wallets[user_id_str]['updated_at'] = datetime.now().isoformat()
    
    # ثبت تراکنش
    transaction_id = get_next_id(transactions)
    transactions[transaction_id] = {
        'user_id': user_id_str,
        'amount': amount,
        'type': transaction_type,
        'description': description,
        'balance_after': wallets[user_id_str]['balance'],
        'created_at': datetime.now().isoformat()
    }
    
    save_json(WALLETS_FILE, wallets)
    save_json(TRANSACTIONS_FILE, transactions)
    return wallets[user_id_str]['balance']

def transfer_balance(sender_id, receiver_id, amount):
    """انتقال اعتبار بین کاربران"""
    sender_wallet = get_wallet(sender_id)
    
    if sender_wallet['balance'] < amount:
        return False, "موجودی کافی نیست"
    
    # کسر از فرستنده
    update_balance(sender_id, -amount, "transfer_out", f"انتقال به کاربر {receiver_id}")
    
    # افزودن به گیرنده
    update_balance(receiver_id, amount, "transfer_in", f"دریافت از کاربر {sender_id}")
    
    return True, "انتقال با موفقیت انجام شد"

# ==================== توابع کد تخفیف ====================
def create_discount_code(code, discount_percent, max_uses=100, expires_at=None):
    """ایجاد کد تخفیف جدید"""
    discount_codes = load_json(DISCOUNT_CODES_FILE)
    
    discount_codes[code] = {
        'discount_percent': discount_percent,
        'max_uses': max_uses,
        'used_count': 0,
        'expires_at': expires_at,
        'created_at': datetime.now().isoformat()
    }
    
    save_json(DISCOUNT_CODES_FILE, discount_codes)

def use_discount_code(user_id, code):
    """استفاده از کد تخفیف"""
    discount_codes = load_json(DISCOUNT_CODES_FILE)
    
    if code not in discount_codes:
        return False, "کد تخفیف نامعتبر"
    
    discount = discount_codes[code]
    
    # بررسی انقضا
    if discount['expires_at'] and datetime.fromisoformat(discount['expires_at']) < datetime.now():
        return False, "کد تخفیف منقضی شده"
    
    # بررسی تعداد استفاده
    if discount['used_count'] >= discount['max_uses']:
        return False, "کد تخفیف تمام شده"
    
    # افزایش تعداد استفاده
    discount['used_count'] += 1
    discount_codes[code] = discount
    save_json(DISCOUNT_CODES_FILE, discount_codes)
    
    return True, discount['discount_percent']
#======================================================

#___________________تنظیمات ___________________
load_dotenv()
BOT_TOKEN = ""
if not BOT_TOKEN:
    raise SystemExit("بات token تعریف نشده!")

# برای دیباگ کردن 
telebot.logger.setLevel(logging.INFO)
logger = telebot.logger

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")

#__________________داده ها_______________________
# فقط برای stateهای موقت (همونجا باقی میمونن)
ORDER_FLOW = {}
PROFILE_FLOW = {}  # برای مراحل تکمیل پروفایل
ADMIN_FLOW = {}    # برای stateهای ادمین
SEARCH_FLOW = {}

ADMINS = defaultdict(dict)  # مدیران: user_id => {"role": "admin", "name": "نام ادمین"}

# پیام‌های پشتیبانی - اینم نگه دار
SUPPORT_MESSAGES = defaultdict(list)  # user_id => [{"message": "متن پیام", "timestamp": زمان}]

#=====================توابع جستجو====================
def get_search_state(user_id: int) -> dict:
    """دریافت state جستجو"""
    return SEARCH_FLOW.get(user_id, {})

def set_search_state(user_id: int, state: dict) -> None:
    """تنظیم state جستجو"""
    SEARCH_FLOW[user_id] = state

def clear_search_state(user_id: int) -> None:
    """پاک کردن state جستجو"""
    if user_id in SEARCH_FLOW:
        del SEARCH_FLOW[user_id]

# ==================== توابع مدیریت state ====================
def get_admin_state(user_id: int) -> dict:
    """دریافت state ادمین"""
    return ADMIN_FLOW.get(user_id, {})

def set_admin_state(user_id: int, state: dict) -> None:
    """تنظیم state ادمین"""
    ADMIN_FLOW[user_id] = state

def clear_admin_state(user_id: int) -> None:
    """پاک کردن state ادمین"""
    if user_id in ADMIN_FLOW:
        del ADMIN_FLOW[user_id]

def log_admin_action(user_id: int, action: str, details: str = "") -> None:
    """ثبت لاگ اقدامات ادمین"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    logger.info(f"[ADMIN] {timestamp} - User {user_id} - {action} - {details}")

def log_user_action(user_id: int, action: str, details: str = "") -> None:
    """ثبت لاگ اقدامات کاربران"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    logger.info(f"[USER] {timestamp} - User {user_id} - {action} - {details}")

def log_error(error_message: str, user_id: int = None) -> None:
    """ثبت لاگ خطاها"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if user_id:
        logger.error(f"[ERROR] {timestamp} - User {user_id} - {error_message}")
    else:
        logger.error(f"[ERROR] {timestamp} - {error_message}")

def get_profile_state(user_id: int) -> dict:
    """دریافت state پروفایل"""
    return PROFILE_FLOW.get(user_id, {})

def set_profile_state(user_id: int, state: dict) -> None:
    """تنظیم state پروفایل"""
    PROFILE_FLOW[user_id] = state

def clear_profile_state(user_id: int) -> None:
    """پاک کردن state پروفایل"""
    if user_id in PROFILE_FLOW:
        del PROFILE_FLOW[user_id]

# ==================== پایان توابع مدیریت state ====================

#___________________توابع کمکی_______________________
def money(n: int) -> str:
    return f"{n:,}تومان"

def build_profile_summary(profile: dict) -> str:
    """ساخت خلاصه پروفایل"""
    return (
        "✅ پروفایل شما تکمیل شد!\n\n"
        f"🧑🏻 نام: {profile.get('fullname', 'ثبت نشده')}\n"
        f"📱 شماره: {profile.get('phone', 'ثبت نشده')}\n"
        f"📍 آدرس: {profile.get('address', 'ثبت نشده')}\n"
        f"📮 کد پستی: {profile.get('postalcode', 'ثبت نشده')}\n"
        f"📧 ایمیل: {profile.get('email', 'ثبت نشده')}\n\n"
        "می‌توانید اطلاعات را ویرایش کنید یا به خرید ادامه دهید."
    )

def complete_single_field_edit(message, state, user_id):
    """پس از ویرایش یک فیلد خاص، به منوی ویرایش بازگردید"""
    profile = state["profile"]
    field_to_edit = state.get("field_to_edit", "")
    
    # پیام تأیید برای فیلد ویرایش شده
    field_names = {
        "fullname": "نام",
        "phone": "شماره تماس", 
        "address": "آدرس",
        "postalcode": "کد پستی",
        "email": "ایمیل"
    }
    
    bot.reply_to(message, f"✅ {field_names.get(field_to_edit, field_to_edit)} با موفقیت ویرایش شد!")
    
    # نمایش پروفایل کامل و بازگشت به منوی ویرایش
    bot.send_message(message.chat.id, build_profile_summary(profile), 
                   reply_markup=profile_completion_keyboard())
    
    # حذف کاربر از جریان پروفایل (اما اطلاعات پروفایل رو نگه دار)
    if user_id in PROFILE_FLOW:
        profile_data = get_profile_state(user_id)["profile"]
        set_profile_state(user_id, {"profile": profile_data})

def catalog_keyboard() -> InlineKeyboardMarkup:
    mkcatalog = InlineKeyboardMarkup(row_width=1)
    products = get_all_products()  
    for pid, p in products.items():
        mkcatalog.add(InlineKeyboardButton(f"{p['name']} - {money(p['price'])}", callback_data=f"prod:{pid}"))
    mkcatalog.add(InlineKeyboardButton("مشاهده سبد خرید", callback_data="cart:view"))
    return mkcatalog

def product_keyboard(pid: int) -> InlineKeyboardMarkup:
    mkproduct = InlineKeyboardMarkup(row_width=1)
    mkproduct.add(InlineKeyboardButton("افزودن به سبد خرید➕", callback_data=f"cart:add:{pid}"))
    mkproduct.add(InlineKeyboardButton("بازگشت به کاتالوگ➡", callback_data="catalog"))
    return mkproduct

def cart_keyboard() -> InlineKeyboardMarkup:
    mkcart = InlineKeyboardMarkup(row_width=2)
    mkcart.add(
        InlineKeyboardButton("ثبت سفارش✅", callback_data="checkout"),
        InlineKeyboardButton("خالی کردن سبد خرید🗑", callback_data="cart:clear")
    )
    mkcart.add(InlineKeyboardButton("ادامه خرید🛒", callback_data="catalog"))
    return mkcart

def build_cart_text(user_id: int) -> tuple[str, int]:
    cart_items = get_cart(user_id)  # ✅ به جای CARTS[user_id]
    if not cart_items:
        return "سبد خرید شما خالی است ", 0
    
    products = get_all_products()  # ✅ به جای PRODUCTS
    lines = ["سبد خرید شما:"]
    total = 0
    
    for pid, qty in cart_items.items():
        product = products.get(pid)
        if not product:
            continue
        subtotal = product["price"] * qty
        total += subtotal
        lines.append(f"{product['name']} * {qty} = {money(subtotal)}")
    
    lines.append(f"\n جمع کل: {money(total)}")
    return "\n".join(lines), total

def start_keyboard() -> InlineKeyboardMarkup:
    """کیبورد منوی اصلی"""
    mkstart = InlineKeyboardMarkup(row_width=1)
    mkstart.add(InlineKeyboardButton("پروفایل کاربری🧑🏻", callback_data="profile:start"))
    mkstart.add(InlineKeyboardButton("لیست محصولات🛒", callback_data="catalog"))
    mkstart.add(InlineKeyboardButton("🔍 جستجوی محصول", callback_data="search:start"))
    mkstart.add(InlineKeyboardButton("سبد خرید🛍️", callback_data="cart:view"))
    mkstart.add(InlineKeyboardButton("💰 کیف پول", callback_data="wallet:main"))
    return mkstart

def wallet_keyboard() -> InlineKeyboardMarkup:
    """کیبورد اصلی کیف پول"""
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("💰 موجودی شما", callback_data="wallet:balance"),
        InlineKeyboardButton("💳 افزودن موجودی", callback_data="wallet:deposit")
    )
    keyboard.add(
        InlineKeyboardButton("🎫 کد تخفیف", callback_data="wallet:discount"),
        InlineKeyboardButton("↔️ انتقال اعتبار", callback_data="wallet:transfer")
    )
    keyboard.add(
        InlineKeyboardButton("📖 راهنما", callback_data="wallet:help"),
        InlineKeyboardButton("📞 پشتیبانی", callback_data="wallet:support")
    )
    keyboard.add(InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu"))
    return keyboard

def profile_step_keyboard(step: str) -> InlineKeyboardMarkup:
    mkpro = InlineKeyboardMarkup(row_width=1)
    if step == "phone":
        mkpro.add(InlineKeyboardButton("برگشت به نام⬅", callback_data="profile:back:fullname"))
    elif step == "address":
        mkpro.add(InlineKeyboardButton("برگشت به شماره⬅", callback_data="profile:back:phone"))    
    elif step == "postalcode":
        mkpro.add(InlineKeyboardButton("برگشت به آدرس⬅", callback_data="profile:back:address"))
    elif step == "email":
        mkpro.add(InlineKeyboardButton("برگشت به کد پستی⬅", callback_data="profile:back:postalcode"))
    return mkpro

def profile_step_keyboard_with_skip(step: str) -> InlineKeyboardMarkup:
    """کیبورد مراحل پروفایل با دکمه رد کردن"""
    mkpro = InlineKeyboardMarkup(row_width=2)
    
    if step == "phone":
        mkpro.add(
            InlineKeyboardButton("برگشت به نام⬅", callback_data="profile:back:fullname"),
            InlineKeyboardButton("رد کردن این مرحله⏭", callback_data=f"profile:skip:{step}")
        )
    elif step == "address":
        mkpro.add(
            InlineKeyboardButton("برگشت به شماره⬅", callback_data="profile:back:phone"),
            InlineKeyboardButton("رد کردن این مرحله⏭", callback_data=f"profile:skip:{step}")
        )
    elif step == "postalcode":
        mkpro.add(
            InlineKeyboardButton("برگشت به آدرس⬅", callback_data="profile:back:address"),
            InlineKeyboardButton("رد کردن این مرحله⏭", callback_data=f"profile:skip:{step}")
        )
    elif step == "email":
        mkpro.add(
            InlineKeyboardButton("برگشت به کد پستی⬅", callback_data="profile:back:postalcode"),
            InlineKeyboardButton("رد کردن این مرحله⏭", callback_data=f"profile:skip:{step}")
        )
    return mkpro

def profile_edit_keyboard() -> InlineKeyboardMarkup:
    """کیبورد ویرایش پروفایل"""
    mkedit = InlineKeyboardMarkup(row_width=2)
    mkedit.add(
        InlineKeyboardButton("ویرایش نام✏️", callback_data="profile:edit:fullname"),
        InlineKeyboardButton("ویرایش شماره📱", callback_data="profile:edit:phone")
    )
    mkedit.add(
        InlineKeyboardButton("ویرایش آدرس📍", callback_data="profile:edit:address"),
        InlineKeyboardButton("ویرایش کد پستی📮", callback_data="profile:edit:postalcode")
    )
    mkedit.add(
        InlineKeyboardButton("ویرایش ایمیل📧", callback_data="profile:edit:email"),
        InlineKeyboardButton("بازگشت به منوی اصلی🏠", callback_data="main_menu")
    )
    return mkedit

def profile_completion_keyboard() -> InlineKeyboardMarkup:
    """کیبورد پس از تکمیل پروفایل"""
    mkcomplete = InlineKeyboardMarkup(row_width=1)
    mkcomplete.add(InlineKeyboardButton("ویرایش پروفایل✏️", callback_data="profile:edit"))
    mkcomplete.add(InlineKeyboardButton("منوی اصلی🏠", callback_data="main_menu"))
    return mkcomplete

def catalog_keyboard_with_floating() -> InlineKeyboardMarkup:
    """کیبورد کاتالوگ با منوی شناور"""
    combined = InlineKeyboardMarkup()
    
    # اضافه کردن محصولات
    products = get_all_products()  # ✅ تغییر به تابع جدید
    for pid, p in products.items():
        combined.add(InlineKeyboardButton(f"{p['name']} - {money(p['price'])}", callback_data=f"prod:{pid}"))
    
    combined.add(InlineKeyboardButton("مشاهده سبد خرید", callback_data="cart:view"))
    combined.add(InlineKeyboardButton("❤️ علاقه‌مندی ها", callback_data="favorites"))
    combined.add(InlineKeyboardButton("💰 کیف پول", callback_data="wallet:main"))

    # اضافه کردن منوی شناور
    combined.row(
        InlineKeyboardButton("🏠 منوی اصلی", callback_data="main_menu"),
        InlineKeyboardButton("🛒 سبد خرید", callback_data="cart:view")
    )
    combined.add(InlineKeyboardButton("📞 پشتیبانی", callback_data="support"))
    
    return combined

def cart_keyboard_with_floating() -> InlineKeyboardMarkup:
    """کیبورد سبد خرید با منوی شناور"""
    combined = InlineKeyboardMarkup(row_width=2)
    
    # دکمه‌های اصلی سبد خرید
    combined.add(
        InlineKeyboardButton("ثبت سفارش✅", callback_data="checkout"),
        InlineKeyboardButton("خالی کردن سبد خرید🗑", callback_data="cart:clear")
    )
    combined.add(InlineKeyboardButton("ادامه خرید🛒", callback_data="catalog"))
    
    # منوی شناور
    combined.row(
        InlineKeyboardButton("🏠 منوی اصلی", callback_data="main_menu"),
        InlineKeyboardButton("📦 محصولات", callback_data="catalog")
    )
    combined.add(InlineKeyboardButton("📞 پشتیبانی", callback_data="support"))
    
    return combined

# منوی شناور پایین صفحه (Reply Keyboard)
def main_reply_keyboard():
    """منوی شناور اصلی"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    keyboard.add(
        KeyboardButton("🧑🏻 پروفایل"),
        KeyboardButton("📦 محصولات"),
        KeyboardButton("🔍 جستجو"),
        KeyboardButton("🛒 سبد خرید"),
        KeyboardButton("💰 کیف پول")
    )
    keyboard.add(KeyboardButton("📞 پشتیبانی"))
    return keyboard

def remove_reply_keyboard():
    """حذف منوی شناور"""
    return ReplyKeyboardRemove(selective=False)

def profile_reply_keyboard():
    """منوی شناور برای بخش پروفایل"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    keyboard.add(
        KeyboardButton("🔙 بازگشت"),
        KeyboardButton("🏠 منوی اصلی")
    )
    return keyboard

def catalog_reply_keyboard():
    """منوی شناور برای بخش محصولات"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    keyboard.add(
        KeyboardButton("🛒 سبد خرید"),
        KeyboardButton("🧑🏻 پروفایل"),
        KeyboardButton("🏠 منوی اصلی"),
        KeyboardButton("📞 پشتیبانی")
    )
    return keyboard

def cart_reply_keyboard():
    """منوی شناور برای بخش سبد خرید"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    keyboard.add(
        KeyboardButton("📦 ادامه خرید"),
        KeyboardButton("🧑🏻 پروفایل"),
        KeyboardButton("🏠 منوی اصلی"),
        KeyboardButton("📞 پشتیبانی")
    )
    return keyboard

# ==================== توابع صفحه محصول ====================
def product_details_keyboard(pid: int, user_id: int = None) -> InlineKeyboardMarkup:
    """کیبورد صفحه محصول با امکانات کامل"""
    keyboard = InlineKeyboardMarkup(row_width=2)
    
    # دکمه‌های علاقه‌مندی
    is_fav = is_favorite(user_id, pid) if user_id else False 
    
    if is_fav:
        keyboard.add(InlineKeyboardButton("❌ حذف از علاقه‌مندی", callback_data=f"fav:remove:{pid}"))
    else:
        keyboard.add(InlineKeyboardButton("❤️ افزودن به علاقه‌مندی", callback_data=f"fav:add:{pid}"))
    
    # دکمه نمایش عکس اگر موجود باشد
    product = get_product(pid)
    photo_url = product.get("photo_url") or product.get("photo") if product else None
    
    if photo_url:
        keyboard.add(InlineKeyboardButton("📸 مشاهده عکس محصول", callback_data=f"prod:photo:{pid}"))

    # دکمه‌های محصول قبلی/بعدی
    products = get_all_products()
    product_ids = list(products.keys())
    
    # مطمئن شو pid string هست
    pid_str = str(pid)
    
    try:
        current_index = product_ids.index(pid_str)
        navigation_buttons = []
        
        if current_index > 0:
            navigation_buttons.append(InlineKeyboardButton("⬅️ محصول قبلی", callback_data=f"prod:prev:{pid_str}"))
        if current_index < len(product_ids) - 1:
            navigation_buttons.append(InlineKeyboardButton("محصول بعدی ➡️", callback_data=f"prod:next:{pid_str}"))
        
        if navigation_buttons:
            keyboard.row(*navigation_buttons)
            
    except ValueError:
        logger.error(f"Product ID {pid_str} not found in product list")
    
    # دکمه‌های اصلی
    keyboard.add(InlineKeyboardButton("🛒 افزودن به سبد خرید", callback_data=f"cart:add:{pid}"))
    keyboard.add(InlineKeyboardButton("📦 بازگشت به کاتالوگ", callback_data="catalog"))
    
    return keyboard

def build_product_message(pid: int, user_id: int = None) -> str:
    """ساخت پیام کامل محصول"""
    try:
        product = get_product(pid)
        if not product:
            return "محصول یافت نشد"
    
        # مقداردهی پیش‌فرض برای فیلدهای ممکنه وجود نداشته باشه
        name = product.get("name", "بدون نام")
        price = product.get("price", 0)
        post_cost = product.get("post_cost", 0)
        desc = product.get("desc", "بدون توضیحات")
        code = product.get("code", f"PRD{pid}")

        photo_url = product.get("photo_url") or product.get("photo") 
        
        total_price = price + post_cost
        
        message = (
            f"🏷️ <b>{name}</b>\n\n"
            f"📦 <b>کد محصول:</b> {code}\n"
            f"💰 <b>قیمت محصول:</b> {money(price)}\n"
            f"🚚 <b>هزینه پست:</b> {money(post_cost)}\n"
            f"💵 <b>قیمت نهایی:</b> {money(total_price)}\n\n"
            f"📝 <b>توضیحات:</b>\n{desc}\n\n"
            f"🆔 <i>کد: {pid}</i>"
        )
        return message
    except Exception as e:
        logger.error(f"Error in build_product_message: {e}")
        return "خطا در نمایش محصول"

@bot.message_handler(commands=["debug_product"])
def debug_product(message):
    """دیباگ محصولات"""
    products = get_all_products()
    
    if not products:
        bot.reply_to(message, "❌ هیچ محصولی وجود ندارد!")
        return
    
    debug_text = "📋 محصولات موجود:\n\n"
    for pid, product in products.items():
        debug_text += f"🆔 {pid}: {product.get('name', 'بدون نام')}\n"
        debug_text += f"   قیمت: {money(product.get('price', 0))}\n"
        debug_text += f"   موجود: {'✅' if product.get('is_active', True) else '❌'}\n"
        debug_text += f"   عکس: {'✅' if product.get('photo') else '❌'}\n\n"
    
    bot.reply_to(message, debug_text)

@bot.message_handler(commands=["test_product"])
def test_product(message):
    """تست نمایش محصول"""
    products = get_all_products()
    if products:
        first_pid = list(products.keys())[0]
        product = get_product(first_pid)
        
        if product:
            message_text = build_product_message(first_pid, message.from_user.id)
            bot.reply_to(message, message_text)
        else:
            bot.reply_to(message, "❌ محصول پیدا نشد")
    else:
        bot.reply_to(message, "❌ هیچ محصولی وجود ندارد")

@bot.message_handler(commands=["check_products"])
def check_products(message):
    """بررسی محصولات و شناسه‌ها"""
    products = get_all_products()
    
    if not products:
        bot.reply_to(message, "❌ هیچ محصولی وجود ندارد!")
        return
    
    debug_text = "🔍 بررسی محصولات:\n\n"
    for pid, product in products.items():
        debug_text += f"🆔 شناسه: '{pid}' (نوع: {type(pid).__name__})\n"
        debug_text += f"   نام: {product.get('name', 'بدون نام')}\n"
        debug_text += f"   قیمت: {money(product.get('price', 0))}\n\n"
    
    debug_text += f"📋 لیست شناسه‌ها: {list(products.keys())}"
    
    bot.reply_to(message, debug_text)

# ==================== پایان توابع صفحه محصول ====================

#تعریف توابع پنل ادمین
def is_admin(user_id: int) -> bool:
    """بررسی آیا کاربر ادمین است"""
    return user_id in ADMINS

def admin_keyboard() -> InlineKeyboardMarkup:
    """کیبورد پنل ادمین"""
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("📢 ارسال تبلیغ", callback_data="admin:broadcast"),
        InlineKeyboardButton("📦 مدیریت محصولات", callback_data="admin:products")
    )
    keyboard.add(
        InlineKeyboardButton("📩 پیام‌های پشتیبانی", callback_data="admin:support"),
        InlineKeyboardButton("👥 مدیریت ادمین‌ها", callback_data="admin:admins")
    )
    keyboard.add(
        InlineKeyboardButton("📊 آمار کاربران", callback_data="admin:stats"),  # ✅ این خط رو اضافه کن
        InlineKeyboardButton("🔙 بازگشت به منوی اصلی", callback_data="main_menu")
    )
    return keyboard

def products_management_keyboard() -> InlineKeyboardMarkup:
    """کیبورد مدیریت محصولات"""
    keyboard = InlineKeyboardMarkup(row_width=1)
    keyboard.add(
        InlineKeyboardButton("➕ افزودن محصول", callback_data="admin:add_product"),
        InlineKeyboardButton("✏️ ویرایش محصول", callback_data="admin:edit_product"),
        InlineKeyboardButton("🗑️ حذف محصول", callback_data="admin:delete_product"),
        InlineKeyboardButton("🔙 بازگشت به پنل ادمین", callback_data="admin:back")
    )
    return keyboard

def admins_management_keyboard() -> InlineKeyboardMarkup:
    """کیبورد مدیریت ادمین‌ها"""
    keyboard = InlineKeyboardMarkup(row_width=1)
    keyboard.add(
        InlineKeyboardButton("➕ افزودن ادمین", callback_data="admin:add_admin"),
        InlineKeyboardButton("🗑️ حذف ادمین", callback_data="admin:remove_admin"),
        InlineKeyboardButton("📋 لیست ادمین‌ها", callback_data="admin:list_admins"),
        InlineKeyboardButton("🔙 بازگشت به پنل ادمین", callback_data="admin:back")
    )
    return keyboard

def support_messages_keyboard() -> InlineKeyboardMarkup:
    """کیبورد پیام‌های پشتیبانی"""
    keyboard = InlineKeyboardMarkup(row_width=1)
    keyboard.add(
        InlineKeyboardButton("📋 مشاهده پیام‌ها", callback_data="admin:view_messages"),
        InlineKeyboardButton("📤 پاسخ به کاربر", callback_data="admin:reply_user"),
        InlineKeyboardButton("🔙 بازگشت به پنل ادمین", callback_data="admin:back")
    )
    return keyboard

#------------------هندلر ها----------------------
@bot.message_handler(commands=["start"])
def start_cmd(message):
    user = message.from_user
    user_id = user.id
    logger.info(f"/start from @{user.username} (ID: {user_id})")
    log_user_action(user_id, "start", f"Username: @{user.username}")

    # ذخیره کاربر در فایل
    user_data = {
        'user_id': user_id,
        'username': user.username,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'profile_complete': False
    }
    save_user(user_data)

    # بررسی آیا کاربر پروفایل کامل دارد
    existing_user = get_user(user_id)
    if existing_user and existing_user.get('profile_complete'):
        bot.send_message(
            message.chat.id, 
            f"سلام {user.first_name} عزیز! به فروشگاه جذاب تلگرامی خوش آمدید 🎇🎇\n\n"
            f"پروفایل شما از قبل تکمیل است:\n\n"
            f"🧑🏻 نام: {existing_user.get('fullname', 'ثبت نشده')}\n"
            f"📱 شماره: {existing_user.get('phone', 'ثبت نشده')}\n"
            f"📍 آدرس: {existing_user.get('address', 'ثبت نشده')}\n"
            f"📮 کد پستی: {existing_user.get('postal_code', 'ثبت نشده')}\n"
            f"📧 ایمیل: {existing_user.get('email', 'ثبت نشده')}\n\n"
            "می‌توانید پروفایل را ویرایش کنید یا به خرید ادامه دهید:",
            reply_markup=main_reply_keyboard()
        )
    else:
        bot.send_message(
            message.chat.id, 
            f"سلام {user.first_name} عزیز! به فروشگاه جذاب تلگرامی خوش آمدید 🎇🎇\n"
            "لطفاً برای استفاده از ربات پروفایل خود را کامل کنید:",
            reply_markup=main_reply_keyboard()
        )

@bot.message_handler(commands=["test_wallet"])
def test_wallet(message):
    """تست کیف پول"""
    try:
        bot.send_message(
            message.chat.id,
            "💰 تست کیف پول - کیبورد باید نمایش داده بشه:",
            reply_markup=wallet_keyboard()
        )
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ خطا: {e}")

@bot.message_handler(commands=["catalog"])
def catalog_cmd(message):
    products = get_all_products()  # ✅ تغییر به تابع جدید
    catalog_text = "📦 لیست محصولات:\n\n"
    for pid, product in products.items():
        catalog_text += f"{product['name']} - {money(product['price'])}\n"
    
    bot.send_message(message.chat.id, catalog_text, reply_markup=catalog_keyboard_with_floating())

@bot.message_handler(commands=["cart"])
def cart_cmd(message):
    text, _ = build_cart_text(message.from_user.id)
    bot.send_message(message.chat.id, text, 
                   reply_markup=cart_keyboard_with_floating())

@bot.message_handler(commands=["testmenu"])
def test_menu_cmd(message):
    """دستور تست برای بررسی منوهای شناور"""
    test_text = "🔧 تست منوهای شناور\n\n"
    
    # تست منوی محصولات
    bot.send_message(message.chat.id, test_text + "منوی محصولات:", 
                   reply_markup=catalog_keyboard_with_floating())
    
    # تست منوی سبد خرید
    bot.send_message(message.chat.id, test_text + "منوی سبد خرید:", 
                   reply_markup=cart_keyboard_with_floating())

# دستور ارسال ادمین
@bot.message_handler(commands=["admin"])
def admin_cmd(message):
    user_id = message.from_user.id
    if is_admin(user_id):
        bot.send_message(
            message.chat.id,
            "👨‍💼 پنل مدیریت ادمین\n\n"
            "لطفاً یکی از گزینه‌های زیر را انتخاب کنید:",
            reply_markup=admin_keyboard()
        )
    else:
        bot.send_message(message.chat.id, "⛔ شما دسترسی به پنل ادمین ندارید.")

@bot.message_handler(commands=["init_files"])
def init_files(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "❌ فقط ادمین می‌تواند این دستور را اجرا کند.")
        return
    
    # ایجاد همه فایل‌ها با ساختار اولیه
    files_to_create = {
        "users.json": {},
        "products.json": {},
        "carts.json": {},
        "favorites.json": {},
        "wallets.json": {},
        "discount_codes.json": {},
        "transactions.json": {},
        "ratings.json": {},
        "user_behavior.json": {}
    }
    
    created_count = 0
    for filename, content in files_to_create.items():
        try:
            save_json(filename, content)
            created_count += 1
            logger.info(f"File created: {filename}")
        except Exception as e:
            logger.error(f"Error creating {filename}: {e}")
    
    bot.reply_to(message, f"✅ {created_count} فایل با موفقیت ایجاد شدند!")

@bot.message_handler(commands=["add_samples"])
def add_samples(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "❌ فقط ادمین می‌تواند این دستور را اجرا کند.")
        return
   
    # محصولات نمونه
    sample_products = {
        "1": {
            "id": 1,
            "name": "آیفون 13",
            "price": 25000000,
            "post_cost": 50000,
            "desc": "گوشی آیفون 13 پرومکس با حافظه 128GB - بهترین کیفیت دوربین",
            "code": "IPH13-128",
            "photo": None,
            "is_active": True,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        },
        "2": {
            "id": 2,
            "name": "سامسونگ S23",
            "price": 18000000,
            "post_cost": 45000,
            "desc": "گوشی سامسونگ گلکسی S23 اولترا - صفحه نمایش 6.8 اینچی",
            "code": "S23-ULTRA",
            "photo": None,
            "is_active": True,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        },
        "3": {
            "id": 3,
            "name": "هواوی P50",
            "price": 15000000,
            "post_cost": 40000,
            "desc": "گوشی هواوی P50 پرو - دوربین لایکا",
            "code": "HWP50-PRO",
            "photo": None,
            "is_active": True,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
    }
    
    try:
        save_json(PRODUCTS_FILE, sample_products)
        bot.reply_to(message, "✅ 3 محصول نمونه با موفقیت اضافه شدند!\n\n📦 برای مشاهده: /catalog")
    except Exception as e:
        logger.error(f"Error adding samples: {e}")
        bot.reply_to(message, "❌ خطا در اضافه کردن محصولات نمونه.")

@bot.message_handler(commands=["add_photos"])
def add_photos_to_products(message):
    """اضافه کردن عکس به محصولات موجود"""
    if not is_admin(message.from_user.id):
        return
    
    # لینک‌های عکس محصولات
    product_photos = {
        "1": "https://hexstore.ir/wp-content/uploads/2021/09/apple-iphone-13-mini-all-colors.webp",
        "2": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTaY7Np5_GsxelIzb3ycKZ_yhIqAHhS1BcKvw&s", 
        "3": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSUZ2W9mqhZNPhCtwcCofdhplR5YkF28v5OmQ&s"
    }
    
    products = get_all_products()
    updated_count = 0
    
    for pid, photo_url in product_photos.items():
        if pid in products:
            products[pid]["photo_url"] = photo_url
            products[pid]["updated_at"] = datetime.now().isoformat()
            updated_count += 1
            logger.info(f"Added photo to product {pid}")
    
    save_json(PRODUCTS_FILE, products)
    bot.reply_to(message, f"✅ عکس به {updated_count} محصول اضافه شد!")

@bot.message_handler(commands=["check_photos"])
def check_photos(message):
    """بررسی عکس‌های محصولات"""
    products = get_all_products()
    
    if not products:
        bot.reply_to(message, "❌ هیچ محصولی وجود ندارد!")
        return
    
    debug_text = "📸 بررسی عکس محصولات:\n\n"
    for pid, product in products.items():
        has_photo = "✅" if product.get("photo_url") else "❌"
        debug_text += f"🆔 {pid}: {product.get('name')} - عکس: {has_photo}\n"
        if product.get("photo_url"):
            debug_text += f"   لینک: {product.get('photo_url')[:50]}...\n"
        debug_text += "\n"
    
    bot.reply_to(message, debug_text)

@bot.message_handler(commands=["test_photos"])
def test_photos(message):
    """تست نمایش عکس محصولات"""
    products = get_all_products()
    
    if not products:
        bot.reply_to(message, "❌ هیچ محصولی وجود ندارد!")
        return
    
    for pid, product in products.items():
        photo_url = product.get("photo_url") or product.get("photo")
        
        if photo_url:
            try:
                caption = f"📸 تست عکس: {product.get('name')}\n🆔 ID: {pid}"
                bot.send_photo(message.chat.id, photo_url, caption=caption)
            except Exception as e:
                bot.reply_to(message, f"❌ خطا در نمایش عکس محصول {pid}: {e}")
        else:
            bot.reply_to(message, f"❌ محصول {product.get('name')} عکس ندارد")

@bot.message_handler(commands=["add_test_photos"])
def add_test_photos(message):
    """اضافه کردن عکس‌های تست واقعی"""
    if not is_admin(message.from_user.id):
        return
    
    # لینک‌های عکس واقعی از اینترنت
    test_photos = {
        "1": "https://hexstore.ir/wp-content/uploads/2021/09/apple-iphone-13-mini-all-colors.webp",
        "2": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTaY7Np5_GsxelIzb3ycKZ_yhIqAHhS1BcKvw&s", 
        "3": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSUZ2W9mqhZNPhCtwcCofdhplR5YkF28v5OmQ&s"
    }
    
    products = get_all_products()
    updated_count = 0
    
    for pid, photo_url in test_photos.items():
        if pid in products:
            products[pid]["photo_url"] = photo_url
            products[pid]["updated_at"] = datetime.now().isoformat()
            updated_count += 1
            logger.info(f"Added test photo to product {pid}")
    
    save_json(PRODUCTS_FILE, products)
    bot.reply_to(message, f"✅ عکس تست به {updated_count} محصول اضافه شد!")

@bot.message_handler(commands=["search"])
def search_command(message):
    """دستور سریع جستجو"""
    args = message.text.split()[1:]  # گرفتن آرگومان‌ها بعد از /search
    
    if args:
        # جستجوی مستقیم
        query = " ".join(args)
        results = search_products(query, "both")
        
        if results:
            results_text = f"✅ نتایج جستجو برای '{query}':\n\n"
            for pid, product in list(results.items())[:5]:  # فقط 5 نتیجه اول
                results_text += f"• {product['name']} - {money(product['price'])}\n"
            
            if len(results) > 5:
                results_text += f"\n... و {len(results) - 5} نتیجه دیگر"
            
            bot.reply_to(message, results_text, reply_markup=search_results_keyboard(results))
        else:
            bot.reply_to(message, f"❌ هیچ محصولی با عبارت '{query}' یافت نشد.")
    else:
        # نمایش منوی جستجو
        bot.reply_to(
            message,
            "🔍 **سیستم جستجوی محصولات**\n\n"
            "لطفاً نوع جستجو را انتخاب کنید:",
            reply_markup=search_keyboard()
        )
           
@bot.message_handler(func=lambda message: True)
def handle_text_messages(message):
    text = message.text.strip()
    user_id = message.from_user.id
    
    # بخش جستجو
    if text == "🔍 جستجو":
        bot.send_message(
            message.chat.id,
            "🔍 **سیستم جستجوی محصولات**\n\n"
            "لطفاً نوع جستجو را انتخاب کنید:",
            reply_markup=search_keyboard()
        )
        return
    
    # اگر کاربر در حال جستجو است
    elif user_id in SEARCH_FLOW:
        handle_search_flow(message)
        return
    
    if text == "🧑🏻 پروفایل":
        user_data = get_user(user_id)  # ✅ استفاده از تابع جدید
        if user_data and user_data.get('profile_complete'):
            bot.send_message(
                message.chat.id,
                f"پروفایل شما:\n\n"
                f"🧑🏻 نام: {user_data.get('fullname', 'ثبت نشده')}\n"
                f"📱 شماره: {user_data.get('phone', 'ثبت نشده')}\n"
                f"📍 آدرس: {user_data.get('address', 'ثبت نشده')}\n"
                f"📮 کد پستی: {user_data.get('postal_code', 'ثبت نشده')}\n"
                f"📧 ایمیل: {user_data.get('email', 'ثبت نشده')}",
                reply_markup=profile_completion_keyboard()
            )
        else:
            PROFILE_FLOW[user_id] = {"step": "fullname", "profile": {}}
            bot.send_message(message.chat.id, "نام و نام خانوادگی خود را وارد کنید:", reply_markup=remove_reply_keyboard())
    
    elif text == "📦 محصولات":
        bot.send_message(message.chat.id, "لیست محصولات:", reply_markup=catalog_keyboard_with_floating())
    
    elif text == "🛒 سبد خرید":
        text, _ = build_cart_text(user_id)
        bot.send_message(message.chat.id, text, reply_markup=cart_keyboard_with_floating())
    
    elif text == "🏠 منوی اصلی":
        main_menu_text = "🏠 منوی اصلی\n\nلطفاً یکی از گزینه‌های زیر را انتخاب کنید:"
        mkmain = InlineKeyboardMarkup(row_width=1)
        mkmain.add(InlineKeyboardButton("پروفایل کاربری🧑🏻", callback_data="profile:edit"))
        mkmain.add(InlineKeyboardButton("لیست محصولات🛒", callback_data="catalog"))
        mkmain.add(InlineKeyboardButton("سبد خرید🛍️", callback_data="cart:view"))
        mkmain.add(InlineKeyboardButton("📞 پشتیبانی", callback_data="support"))
        
        bot.send_message(message.chat.id, main_menu_text, reply_markup=mkmain)
    
    elif text == "💰 کیف پول":
        bot.send_message(
            message.chat.id,
            "💰 کیف پول\n\nلطفاً یکی از گزینه‌های زیر را انتخاب کنید:",
            reply_markup=wallet_keyboard()
        )

    elif text == "📞 پشتیبانی":
        if user_id not in SUPPORT_MESSAGES:
            SUPPORT_MESSAGES[user_id] = []
        SUPPORT_MESSAGES[user_id].append({
                "message": text,
                "timestamp": message.date
            })

        bot.send_message(
            message.chat.id,
            "📞 پشتیبانی\n\nلطفاً پیام خود را برای پشتیبانی ارسال کنید:",
            reply_markup=InlineKeyboardMarkup().add(
                InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")
            )
         )
    
    elif text == "🔙 بازگشت":
        bot.send_message(message.chat.id, "به منوی اصلی بازگشتید.", reply_markup=main_reply_keyboard())
    
    elif text == "📦 ادامه خرید":
        bot.send_message(message.chat.id, "لیست محصولات:", reply_markup=catalog_keyboard_with_floating())
    
    else:
        # اگر کاربر در حال ارسال پیام پشتیبانی است
        if user_id in SUPPORT_MESSAGES:
            SUPPORT_MESSAGES[user_id].append({
                "message": text,
                "timestamp": message.date
            })
            bot.reply_to(message, "✅ پیام شما برای پشتیبانی ارسال شد. به زودی پاسخ داده خواهد شد.")
        # اگر کاربر در فرآیند پروفایل است
        elif user_id in PROFILE_FLOW:
            handle_profile_steps(message)
            return

def handle_search_flow(message):
    """مدیریت جریان جستجو"""
    user_id = message.from_user.id
    text = message.text.strip()
    state = get_search_state(user_id)
    
    if not state:
        return
    
    search_type = state.get("type", "name")
    
    if len(text) < 2:
        bot.reply_to(message, "❌ عبارت جستجو باید حداقل ۲ کاراکتر باشد.")
        return
    
    # انجام جستجو
    results = search_products(text, search_type)
    
    if not results:
        bot.reply_to(
            message,
            f"❌ هیچ محصولی با عبارت '{text}' یافت نشد.\n\n"
            "لطفاً عبارت دیگری را امتحان کنید:",
            reply_markup=InlineKeyboardMarkup().add(
                InlineKeyboardButton("🔍 تغییر نوع جستجو", callback_data="search:start")
            )
        )
        return
    
    # ذخیره نتایج برای صفحه‌بندی
    state["results"] = results
    state["query"] = text
    state["page"] = 0
    set_search_state(user_id, state)
    
    # نمایش نتایج
    results_text = (
        f"✅ **نتایج جستجو برای '{text}'**\n\n"
        f"📊 تعداد نتایج: {len(results)} محصول\n\n"
        f"لطفاً محصول مورد نظر را انتخاب کنید:"
    )
    
    bot.reply_to(
        message,
        results_text,
        reply_markup=search_results_keyboard(results, 0)
    )

@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    try:
        logger.info(f"Callback received: {call.data} from user {call.from_user.id}")
        data = call.data
        user_id = call.from_user.id

        if data == "search:start":
            bot.edit_message_text(
                "🔍 **سیستم جستجوی محصولات**\n\n"
                "لطفاً نوع جستجو را انتخاب کنید:",
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                reply_markup=search_keyboard()
            )
            bot.answer_callback_query(call.id)
            return
            
        elif data == "search:by_name":
            set_search_state(user_id, {"type": "name", "step": "get_query"})
            bot.edit_message_text(
                "🔍 **جستجو بر اساس نام محصول**\n\n"
                "لطفاً نام یا بخشی از نام محصول را وارد کنید:",
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                reply_markup=InlineKeyboardMarkup().add(
                    InlineKeyboardButton("🔙 بازگشت", callback_data="search:start")
                )
            )
            bot.answer_callback_query(call.id)
            return
            
        elif data == "search:by_code":
            set_search_state(user_id, {"type": "code", "step": "get_query"})
            bot.edit_message_text(
                "🔢 **جستجو بر اساس کد محصول**\n\n"
                "لطفاً کد یا بخشی از کد محصول را وارد کنید:",
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                reply_markup=InlineKeyboardMarkup().add(
                    InlineKeyboardButton("🔙 بازگشت", callback_data="search:start")
                )
            )
            bot.answer_callback_query(call.id)
            return
            
        elif data == "search:advanced":
            set_search_state(user_id, {"type": "both", "step": "get_query"})
            bot.edit_message_text(
                "🎯 **جستجوی پیشرفته**\n\n"
                "در هر دو فیلد نام و کد محصول جستجو می‌شود.\n"
                "لطفاً عبارت مورد نظر را وارد کنید:",
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                reply_markup=InlineKeyboardMarkup().add(
                    InlineKeyboardButton("🔙 بازگشت", callback_data="search:start")
                )
            )
            bot.answer_callback_query(call.id)
            return
            
        elif data.startswith("search:page:"):
            page = int(data.split(":")[2])
            state = get_search_state(user_id)
            
            if state and "results" in state:
                results = state["results"]
                state["page"] = page
                set_search_state(user_id, state)
                
                bot.edit_message_text(
                    f"✅ **نتایج جستجو برای '{state.get('query', '')}'**\n\n"
                    f"📊 صفحه {page + 1}\n"
                    f"📦 تعداد نتایج: {len(results)} محصول\n\n"
                    f"لطفاً محصول مورد نظر را انتخاب کنید:",
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=search_results_keyboard(results, page)
                )
            bot.answer_callback_query(call.id)
            return
        
        if data == "profile:start":
            set_profile_state(user_id, {"step": "fullname", "profile": {}})
            bot.answer_callback_query(call.id, "لطفا نام خود را وارد کنید")
            bot.send_message(call.message.chat.id, "نام و نام خانوادگی خود را وارد کنید:", reply_markup=remove_reply_keyboard())
            return
            
        elif data.startswith("profile:back:"):
            parts = data.split(":")
            if len(parts) >= 3:
                prev_step = parts[2]
                profile_state = get_profile_state(user_id)
                if profile_state:
                    profile_state["step"] = prev_step
                    set_profile_state(user_id, profile_state)
                    
                prompts = {
                    "fullname": "نام و نام خانوادگی خود را وارد کنید:",
                    "phone": "شماره تماس را وارد کنید:",
                    "address": "آدرس دقیق ارسال محصول را وارد کنید:",
                    "postalcode": "کد پستی را وارد کنید:",
                    "email": "آدرس ایمیل را وارد کنید:"
                }
                
                if prev_step in prompts:
                    bot.edit_message_text(
                        prompts[prev_step],
                        chat_id=call.message.chat.id,
                        message_id=call.message.message_id,
                        reply_markup=profile_step_keyboard_with_skip(prev_step)
                    )
                    bot.answer_callback_query(call.id)
            return
            
        elif data.startswith("profile:skip:"):
            parts = data.split(":")
            if len(parts) >= 3:
                step_to_skip = parts[2]
                profile_state = get_profile_state(user_id)
                if not profile_state:
                    bot.answer_callback_query(call.id, "ابتدا پروفایل خود را شروع کنید.")
                    return
                
                # مقدار پیش فرض برای فیلدهای رد شده
                default_values = {
                    "phone": "ثبت نشده",
                    "address": "ثبت نشده", 
                    "postalcode": "ثبت نشده",
                    "email": "ثبت نشده"
                }
                profile_state["profile"][step_to_skip] = default_values.get(step_to_skip, "ثبت نشده")
                
                # به مرحله بعد برو
                next_steps = {
                    "phone": "address",
                    "address": "postalcode", 
                    "postalcode": "email",
                    "email": "complete"
                }
                
                if step_to_skip in next_steps:
                    next_step = next_steps[step_to_skip]
                    if next_step == "complete":
                        profile = profile_state["profile"]
                        bot.send_message(call.message.chat.id, build_profile_summary(profile), reply_markup=profile_completion_keyboard())
                        clear_profile_state(user_id)
                    else:
                        profile_state["step"] = next_step
                        set_profile_state(user_id, profile_state)
                        prompts = {
                            "address": "آدرس دقیق ارسال محصول را وارد کنید:",
                            "postalcode": "کد پستی را وارد کنید:",
                            "email": "آدرس ایمیل را وارد کنید:"
                        }
                        if next_step in prompts:
                            bot.send_message(call.message.chat.id, prompts[next_step], reply_markup=profile_step_keyboard_with_skip(next_step))
                bot.answer_callback_query(call.id, "این مرحله رد شد")
            return

        elif data == "profile:edit":
            # شروع ویرایش پروفایل
            bot.send_message(call.message.chat.id, "چه قسمتی از پروفایل را می‌خواهید ویرایش کنید؟", 
                           reply_markup=profile_edit_keyboard())
            bot.answer_callback_query(call.id)
            return

        elif data.startswith("profile:edit:"):
            # شروع ویرایش بخش خاصی از پروفایل
            parts = data.split(":")
            if len(parts) >= 3:
                field_to_edit = parts[2]
                
                # اگر کاربر پروفایل قبلی داره، اطلاعات رو نگه دار
                existing_profile = {}
                profile_state = get_profile_state(user_id)
                if profile_state and "profile" in profile_state:
                    existing_profile = profile_state["profile"]
                
                set_profile_state(user_id, {
                    "step": field_to_edit, 
                    "profile": existing_profile, 
                    "editing_single_field": True,
                    "field_to_edit": field_to_edit
                })
                
                edit_prompts = {
                    "fullname": "نام جدید خود را وارد کنید:",
                    "phone": "شماره تماس جدید را وارد کنید:",
                    "address": "آدرس جدید را وارد کنید:",
                    "postalcode": "کد پستی جدید را وارد کنید:",
                    "email": "ایمیل جدید را وارد کنید:"
                }
                
                if field_to_edit in edit_prompts:
                    bot.send_message(call.message.chat.id, edit_prompts[field_to_edit], reply_markup=remove_reply_keyboard())
                    bot.answer_callback_query(call.id)
            return
               
        elif data == "catalog":
            bot.edit_message_text(
                "لیست محصولات:",
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                reply_markup=catalog_keyboard_with_floating()
            )
            bot.answer_callback_query(call.id)
            return

        elif data.startswith("prod:"):
            parts = data.split(":")
            if len(parts) >= 2:
                
                logger.info(f"Product callback: {data}")
                
                if parts[1] == "prev":
                    current_pid = parts[2]
                    products = get_all_products()
                    product_ids = list(products.keys())
                    
                    try:
                        current_index = product_ids.index(str(current_pid))
                        if current_index > 0:
                            prev_pid = product_ids[current_index - 1]
                            product = get_product(prev_pid)
                            if product:
                                message_text = build_product_message(prev_pid, user_id)
                                
                                # بررسی ساده‌تر برای عکس
                                photo_url = product.get("photo_url") or product.get("photo")
                                
                                if photo_url:
                                    try:
                                        bot.send_photo(
                                            call.message.chat.id,
                                            photo_url,
                                            caption=message_text,
                                            reply_markup=product_details_keyboard(prev_pid, user_id)
                                        )
                                        bot.delete_message(call.message.chat.id, call.message.message_id)
                                    except Exception as e:
                                        logger.error(f"Error sending photo: {e}")
                                        # خطا خورد، فقط متن نمایش داده بشه
                                        bot.edit_message_text(
                                            message_text,
                                            chat_id=call.message.chat.id,
                                            message_id=call.message.message_id,
                                            reply_markup=product_details_keyboard(prev_pid, user_id)
                                        )
                                else:
                                    bot.edit_message_text(
                                        message_text,
                                        chat_id=call.message.chat.id,
                                        message_id=call.message.message_id,
                                        reply_markup=product_details_keyboard(prev_pid, user_id)
                                    )
                        else:
                            bot.answer_callback_query(call.id, "📌 این اولین محصول است")
                    except ValueError:
                        bot.answer_callback_query(call.id, "❌ خطا در یافتن محصول")
                        logger.error(f"Error finding product: {current_pid}")
                        
                elif parts[1] == "next":
                    current_pid = parts[2]
                    products = get_all_products()
                    product_ids = list(products.keys())
                    logger.info(f"Next product requested. Current: {current_pid}, All products: {product_ids}")

                    try:
                        current_index = product_ids.index(str(current_pid))
                        if current_index < len(product_ids) - 1:
                            next_pid = product_ids[current_index + 1]
                            product = get_product(next_pid)

                            logger.info(f"Next product found: {next_pid}")

                            if product:
                                message_text = build_product_message(next_pid, user_id)
                                
                                photo_url = product.get("photo_url") or product.get("photo")
                                
                                if photo_url:
                                    try:
                                        bot.send_photo(
                                            call.message.chat.id,
                                            photo_url,
                                            caption=message_text,
                                            reply_markup=product_details_keyboard(next_pid, user_id)
                                        )
                                        bot.delete_message(call.message.chat.id, call.message.message_id)
                                    except Exception as e:
                                        logger.error(f"Error sending photo: {e}")
                                        bot.edit_message_text(
                                            message_text,
                                            chat_id=call.message.chat.id,
                                            message_id=call.message.message_id,
                                            reply_markup=product_details_keyboard(next_pid, user_id)
                                        )
                                else:
                                    bot.edit_message_text(
                                        message_text,
                                        chat_id=call.message.chat.id,
                                        message_id=call.message.message_id,
                                        reply_markup=product_details_keyboard(next_pid, user_id)
                                    )
                        else:
                            bot.answer_callback_query(call.id, "📌 این آخرین محصول است")
                    except ValueError:
                        bot.answer_callback_query(call.id, "❌ خطا در یافتن محصول")
                        logger.error(f"Error finding product: {current_pid}")
                
                else:
                    # نمایش محصول معمولی
                    pid = parts[1]
                    product = get_product(pid)
                    
                    if product:
                        message_text = build_product_message(pid, user_id)
                        
                        photo_url = product.get("photo_url") or product.get("photo")
                        
                        if photo_url:
                            try:
                                bot.send_photo(
                                    call.message.chat.id,
                                    photo_url,
                                    caption=message_text,
                                    reply_markup=product_details_keyboard(pid, user_id)
                                )
                                bot.delete_message(call.message.chat.id, call.message.message_id)
                            except Exception as e:
                                logger.error(f"Error sending photo: {e}")
                                bot.edit_message_text(
                                    message_text,
                                    chat_id=call.message.chat.id,
                                    message_id=call.message.message_id,
                                    reply_markup=product_details_keyboard(pid, user_id)
                                )
                        else:
                            bot.edit_message_text(
                                message_text,
                                chat_id=call.message.chat.id,
                                message_id=call.message.message_id,
                                reply_markup=product_details_keyboard(pid, user_id)
                            )
                    else:
                        bot.answer_callback_query(call.id, "❌ محصول یافت نشد")
# ==================== مدیریت علاقه‌مندی‌ها ====================
        elif data.startswith("fav:add:"):
            parts = data.split(":")
            if len(parts) >= 3:
                try:
                    pid = int(parts[2])
                    if add_to_favorites(user_id, pid):
                        # به روز رسانی صفحه محصول
                        product = get_product(pid)
                        if product:
                            message_text = build_product_message(pid, user_id)
                            bot.edit_message_text(
                                message_text,
                                chat_id=call.message.chat.id,
                                message_id=call.message.message_id,
                                reply_markup=product_details_keyboard(pid, user_id)
                            )
                        bot.answer_callback_query(call.id, "به علاقه‌مندی ها اضافه شد ❤️")
                except ValueError:
                    bot.answer_callback_query(call.id, "شناسه محصول نامعتبر است")
            return

        elif data.startswith("fav:remove:"):
            parts = data.split(":")
            if len(parts) >= 3:
                try:
                    pid = int(parts[2])
                    if remove_from_favorites(user_id, pid):
                        # به روز رسانی صفحه محصول
                        product = get_product(pid)
                        if product:
                            message_text = build_product_message(pid, user_id)
                            bot.edit_message_text(
                                message_text,
                                chat_id=call.message.chat.id,
                                message_id=call.message.message_id,
                                reply_markup=product_details_keyboard(pid, user_id)
                            )
                        bot.answer_callback_query(call.id, "از علاقه‌مندی ها حذف شد 💔")
                except ValueError:
                    bot.answer_callback_query(call.id, "شناسه محصول نامعتبر است")
            return

        elif data == "favorites":
            favorites = get_favorites(user_id)
            if favorites:
                keyboard = InlineKeyboardMarkup(row_width=1)
                for pid in favorites:
                    product = get_product(pid)
                    if product:
                        keyboard.add(InlineKeyboardButton(
                            f"{product['name']} - {money(product['price'])}", 
                            callback_data=f"prod:{pid}"
                        ))
                
                keyboard.add(InlineKeyboardButton("🔙 بازگشت", callback_data="catalog"))
                
                bot.edit_message_text(
                    "❤️ محصولات مورد علاقه شما:",
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=keyboard
                )
            else:
                bot.answer_callback_query(call.id, "لیست علاقه‌مندی های شما خالی است")
            return
# ==================== پایان مدیریت علاقه‌مندی‌ها ====================
                                    
        elif data == "cart:view":
            text, _ = build_cart_text(user_id)
            bot.edit_message_text(
                text,
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                reply_markup=cart_keyboard_with_floating()
            )
            bot.answer_callback_query(call.id)
            return
            
        elif data == "cart:clear":
            clear_cart(user_id)  # ✅ به جای CARTS[user_id].clear()
            text, _ = build_cart_text(user_id)
            bot.edit_message_text(
                text,
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                reply_markup=cart_keyboard_with_floating()
            )
            bot.answer_callback_query(call.id, "سبد خالی شد")
            return

        elif data.startswith("cart:add:"):
            parts = data.split(":")
            if len(parts) >= 3:
                try:
                    pid = int(parts[2])
                    add_to_cart(user_id, pid, 1)  # ✅ به جای CARTS[user_id][pid] += 1
                    bot.answer_callback_query(call.id, "به سبد خرید اضافه شد.")
                except ValueError:
                    bot.answer_callback_query(call.id, "شناسه محصول نامعتبر است")
            return

        elif data == "checkout":
            cart = get_cart(user_id)
            if not cart:
                bot.answer_callback_query(call.id, "سبد شما خالی است")
                return
                
            ORDER_FLOW[user_id] = {"step": "name", "order": {}}
            bot.answer_callback_query(call.id)
            bot.send_message(call.message.chat.id, "نام و نام خانوادگی گیرنده را وارد کنید:", reply_markup=remove_reply_keyboard())
            return

        elif data == "main_menu":
            # بازگشت به منوی اصلی
            main_menu_text = (
                "🏠 منوی اصلی\n\n"
                "لطفاً یکی از گزینه‌های زیر را انتخاب کنید:"
            )
            
            mkmain = InlineKeyboardMarkup(row_width=1)
            mkmain.add(InlineKeyboardButton("پروفایل کاربری🧑🏻", callback_data="profile:edit"))
            mkmain.add(InlineKeyboardButton("لیست محصولات🛒", callback_data="catalog"))
            mkmain.add(InlineKeyboardButton("سبد خرید🛍️", callback_data="cart:view"))
            mkmain.add(InlineKeyboardButton("💰 کیف پول", callback_data="wallet:main"))
            mkmain.add(InlineKeyboardButton("📞 پشتیبانی", callback_data="support"))
            
            bot.edit_message_text(
                main_menu_text,
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                reply_markup=mkmain
            )
            bot.answer_callback_query(call.id)
            return
        
        elif data == "support":
            support_text = (
                "📞 پشتیبانی\n\n"
                "برای ارتباط با پشتیبانی:\n"
                "• ایمیل: support@example.com\n"
                "• تلفن: ۰۲۱-۱۲۳۴۵۶۷۸\n"
                "• ساعت پاسخگویی: ۹ صبح تا ۵ عصر"
            )
            bot.answer_callback_query(call.id, "اطلاعات پشتیبانی")
            bot.send_message(call.message.chat.id, support_text, reply_markup=main_reply_keyboard())
            return
        
        # ==================== هندلرهای کیف پول ====================
        elif data == "wallet:main":
            bot.edit_message_text(
                "💰 کیف پول\n\nلطفاً یکی از گزینه‌های زیر را انتخاب کنید:",
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                reply_markup=wallet_keyboard()
            )
            bot.answer_callback_query(call.id)

        elif data == "wallet:balance":
            wallet = get_wallet(user_id)
            bot.answer_callback_query(call.id)
            bot.send_message(
                call.message.chat.id,
                f"💰 موجودی کیف پول شما:\n\n{wallet['balance']:,} تومان",
                reply_markup=wallet_keyboard()
            )

        elif data == "wallet:deposit":
            set_admin_state(user_id, {"action": "wallet_deposit", "step": "get_amount"})
            bot.answer_callback_query(call.id)
            bot.send_message(
                call.message.chat.id,
                "💳 برای افزودن موجودی، لطفاً مبلغ مورد نظر را به تومان وارد کنید:",
                reply_markup=InlineKeyboardMarkup().add(
                    InlineKeyboardButton("🔙 بازگشت", callback_data="wallet:main")
                )
            )

        elif data == "wallet:discount":
            set_admin_state(user_id, {"action": "wallet_discount", "step": "get_code"})
            bot.answer_callback_query(call.id)
            bot.send_message(
                call.message.chat.id,
                "🎫 لطفاً کد تخفیف خود را وارد کنید:",
                reply_markup=InlineKeyboardMarkup().add(
                    InlineKeyboardButton("🔙 بازگشت", callback_data="wallet:main")
                )
            )

        elif data == "wallet:transfer":
            set_admin_state(user_id, {"action": "wallet_transfer", "step": "get_details"})
            bot.answer_callback_query(call.id)
            bot.send_message(
                call.message.chat.id,
                "↔️ برای انتقال اعتبار، لطفاً اطلاعات را به فرمت زیر وارد کنید:\n\n"
                "آیدی_کاربر مبلغ\n\n"
                "مثال:\n<code>123456789 50000</code>",
                reply_markup=InlineKeyboardMarkup().add(
                    InlineKeyboardButton("🔙 بازگشت", callback_data="wallet:main")
                ),
                parse_mode="HTML"
            )

        elif data == "wallet:help":
            bot.answer_callback_query(call.id)
            bot.send_message(
                call.message.chat.id,
                "📖 راهنمای کیف پول:\n\n"
                "• 💰 موجودی شما: نمایش موجودی فعلی\n"
                "• 💳 افزودن موجودی: افزایش موجودی کیف پول\n"
                "• 🎫 کد تخفیف: استفاده از کدهای تخفیف\n"
                "• ↔️ انتقال اعتبار: ارسال اعتبار به کاربران دیگر\n"
                "• 📞 پشتیبانی: ارتباط با پشتیبانی کیف پول\n\n"
                "⚠️ توجه: حداقل مبلغ واریز ۱۰,۰۰۰ تومان میباشد.",
                reply_markup=InlineKeyboardMarkup().add(
                    InlineKeyboardButton("🔙 بازگشت", callback_data="wallet:main")
                )
            )

        elif data == "wallet:support":
            bot.answer_callback_query(call.id)
            bot.send_message(
                call.message.chat.id,
                "📞 پشتیبانی کیف پول:\n\n"
                "• 📧 ایمیل: wallet-support@example.com\n"
                "• ☎️ تلفن: ۰۲۱-۱۲۳۴۵۶۷۸\n"
                "• 🕒 ساعت پاسخگویی: ۹ صبح تا ۵ عصر\n"
                "• ⚡ پاسخگویی سریع در پیوی: @wallet_support",
                reply_markup=InlineKeyboardMarkup().add(
                    InlineKeyboardButton("🔙 بازگشت", callback_data="wallet:main")
                )
            )
# ==================== پایان هندلرهای کیف پول ====================
        # پنل ادمین
        elif data == "admin:back":
            if is_admin(user_id):
                bot.edit_message_text(
                    "👨‍💼 پنل مدیریت ادمین\n\nلطفاً یکی از گزینه‌های زیر را انتخاب کنید:",
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=admin_keyboard()
                )
            bot.answer_callback_query(call.id)
            return

        elif data == "admin:broadcast":
            if is_admin(user_id):
                set_admin_state(user_id, {"action": "broadcast", "step": "get_message"})
                bot.edit_message_text(
                    "📢 ارسال پیام همگانی\n\nلطفاً پیام خود را ارسال کنید:",
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=InlineKeyboardMarkup().add(
                        InlineKeyboardButton("🔙 بازگشت", callback_data="admin:back")
                    )
                )
            bot.answer_callback_query(call.id)
            return

        elif data == "admin:products":
            if is_admin(user_id):
                bot.edit_message_text(
                    "📦 مدیریت محصولات\n\nلطفاً عمل مورد نظر را انتخاب کنید:",
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=products_management_keyboard()
                )
            bot.answer_callback_query(call.id)
            return

        elif data == "admin:add_product":
            if is_admin(user_id):
                set_admin_state(user_id, {"action": "add_product", "step": "name"})
                bot.send_message(
                    call.message.chat.id,
                    "➕ افزودن محصول جدید\n\nلطفاً نام محصول را وارد کنید:",
                    reply_markup=InlineKeyboardMarkup().add(
                        InlineKeyboardButton("🔙 بازگشت", callback_data="admin:products")
                    )
                )
            bot.answer_callback_query(call.id)
            return

        elif data == "admin:edit_product":
            if is_admin(user_id):
                products = get_all_products()
                keyboard = InlineKeyboardMarkup(row_width=1)
                for pid, product in products.items():
                    keyboard.add(InlineKeyboardButton(
                        f"{product['name']} - {money(product['price'])}",
                        callback_data=f"admin:edit_product:{pid}"
                    ))
                keyboard.add(InlineKeyboardButton("🔙 بازگشت", callback_data="admin:products"))
                
                bot.edit_message_text(
                    "✏️ ویرایش محصول\n\nلطفاً محصول مورد نظر را انتخاب کنید:",
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=keyboard
                )
            bot.answer_callback_query(call.id)
            return

        elif data == "admin:delete_product":
            if is_admin(user_id):
                keyboard = InlineKeyboardMarkup(row_width=1)
                products = get_all_products()
                for pid, product in products.items():
                    keyboard.add(InlineKeyboardButton(
                        f"{product['name']} - {money(product['price'])}",
                        callback_data=f"admin:delete_confirm:{pid}"
                    ))
                    
                bot.edit_message_text(
                    f"✏️ ویرایش محصول: {product['name']}\n\nچه فیلدی را می‌خواهید ویرایش کنید؟",
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=keyboard
                )
            bot.answer_callback_query(call.id)
            return
        
        elif data.startswith("admin:edit_field:"):
            if is_admin(user_id):
                parts = data.split(":")
                pid_str = parts[2]
                field = parts[3]
                
                set_admin_state(user_id, {"action": "edit_product_field", "product_id": pid_str, "field": field})
                
                field_names = {"name": "نام", "price": "قیمت", "desc": "توضیحات"}
                bot.edit_message_text(
                    f"✏️ ویرایش {field_names.get(field, field)}\n\nلطفاً مقدار جدید را وارد کنید:",
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=InlineKeyboardMarkup().add(
                        InlineKeyboardButton("🔙 بازگشت", callback_data=f"admin:edit_product:{pid_str}")  # pid_str نه pid
                    )
                )
            bot.answer_callback_query(call.id)
            return
        
        elif data == "admin:delete_product":
            if is_admin(user_id):
                # نمایش لیست محصولات برای حذف
                keyboard = InlineKeyboardMarkup(row_width=1)
                products = get_all_products()
                for pid, product in products.items():
                    keyboard.add(InlineKeyboardButton(
                        f"{product['name']} - {money(product['price'])}",
                        callback_data=f"admin:delete_confirm:{pid}"
                    ))
                keyboard.add(InlineKeyboardButton("🔙 بازگشت", callback_data="admin:products"))
                
                bot.edit_message_text(
                    "🗑️ حذف محصول\n\nلطفاً محصول مورد نظر را انتخاب کنید:",
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=keyboard
                )
            bot.answer_callback_query(call.id)
            return

        elif data.startswith("admin:delete_confirm:"):
            if is_admin(user_id):
                pid_str = data.split(":")[2]
                product = get_product(pid_str)
                if product:
                    keyboard = InlineKeyboardMarkup(row_width=2)
                    keyboard.add(
                        InlineKeyboardButton("✅ بله، حذف کن", callback_data=f"admin:delete_final:{pid}"),
                        InlineKeyboardButton("❌ خیر، بازگشت", callback_data="admin:delete_product")
                    )
                    
                    bot.edit_message_text(
                        f"⚠️ آیا مطمئن هستید که می‌خواهید محصول '{product['name']}' را حذف کنید؟",
                        chat_id=call.message.chat.id,
                        message_id=call.message.message_id,
                        reply_markup=keyboard
                    )
            bot.answer_callback_query(call.id)
            return

        elif data.startswith("admin:delete_final:"):
            if is_admin(user_id):
                pid_str = data.split(":")[2]
                product = get_product(pid_str)
                if product:
                    product_name = product["name"]
                    delete_product(pid_str)
                    bot.edit_message_text(
                        f"✅ محصول '{product_name}' با موفقیت حذف شد.",
                        chat_id=call.message.chat.id,
                        message_id=call.message.message_id,
                        reply_markup=InlineKeyboardMarkup().add(
                            InlineKeyboardButton("🔙 بازگشت به مدیریت محصولات", callback_data="admin:products")
                        )
                    )
            bot.answer_callback_query(call.id)
            return

        elif data == "admin:support":
            if is_admin(user_id):
                bot.edit_message_text(
                    "📩 مدیریت پیام‌های پشتیبانی\n\nلطفاً عمل مورد نظر را انتخاب کنید:",
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=support_messages_keyboard()
                )
            bot.answer_callback_query(call.id)
            return

        elif data == "admin:view_messages":
            if is_admin(user_id):
                if SUPPORT_MESSAGES:
                    messages_text = "📋 پیام‌های پشتیبانی:\n\n"
                    for uid, messages in SUPPORT_MESSAGES.items():
                        messages_text += f"👤 کاربر {uid}:\n"
                        for msg in messages[-3:]:  # آخرین 3 پیام هر کاربر
                            messages_text += f"• {msg['message']}\n"
                        messages_text += "\n"
                else:
                    messages_text = "📭 هیچ پیام پشتیبانی وجود ندارد."
                
                bot.edit_message_text(
                    messages_text,
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=InlineKeyboardMarkup().add(
                        InlineKeyboardButton("🔙 بازگشت", callback_data="admin:support")
                    )
                )
            bot.answer_callback_query(call.id)
            return

        elif data == "admin:reply_user":
            if is_admin(user_id):
                set_admin_state(user_id, {"action": "reply_support", "step": "select_user"})
                
                keyboard = InlineKeyboardMarkup(row_width=1)
                for uid in SUPPORT_MESSAGES.keys():
                    keyboard.add(InlineKeyboardButton(f"👤 کاربر {uid}", callback_data=f"admin:reply_to:{uid}"))
                keyboard.add(InlineKeyboardButton("🔙 بازگشت", callback_data="admin:support"))
                
                bot.edit_message_text(
                    "👥 انتخاب کاربر برای پاسخ\n\nلطفاً کاربر مورد نظر را انتخاب کنید:",
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=keyboard
                )
            bot.answer_callback_query(call.id)
            return

        elif data.startswith("admin:reply_to:"):
            if is_admin(user_id):
                target_user_id = int(data.split(":")[2])
                set_admin_state(user_id, {"action": "reply_support_message", "target_user": target_user_id})
                
                bot.edit_message_text(
                    f"📤 پاسخ به کاربر {target_user_id}\n\nلطفاً پیام پاسخ را وارد کنید:",
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=InlineKeyboardMarkup().add(
                        InlineKeyboardButton("🔙 بازگشت", callback_data="admin:reply_user")
                    )
                )
            bot.answer_callback_query(call.id)
            return

        elif data == "admin:admins":
            if is_admin(user_id):
                bot.edit_message_text(
                    "👥 مدیریت ادمین‌ها\n\nلطفاً عمل مورد نظر را انتخاب کنید:",
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=admins_management_keyboard()
                )
            bot.answer_callback_query(call.id)
            return

        elif data == "admin:add_admin":
            if is_admin(user_id):
                set_admin_state(user_id, {"action": "add_admin", "step": "get_id"})
                bot.edit_message_text(
                    "➕ افزودن ادمین جدید\n\nلطفاً آیدی عددی کاربر را وارد کنید:",
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=InlineKeyboardMarkup().add(
                        InlineKeyboardButton("🔙 بازگشت", callback_data="admin:admins")
                    )
                )
            bot.answer_callback_query(call.id)
            return

        elif data == "admin:list_admins":
            if is_admin(user_id):
                admins_text = "📋 لیست ادمین‌ها:\n\n"
                for uid, admin_info in ADMINS.items():
                    admins_text += f"👤 آیدی: {uid} - نام: {admin_info.get('name', 'بدون نام')}\n"
                
                bot.edit_message_text(
                    admins_text,
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=InlineKeyboardMarkup().add(
                        InlineKeyboardButton("🔙 بازگشت", callback_data="admin:admins")
                    )
                )
            bot.answer_callback_query(call.id)
            return

        # بعد از admin:list_admins این رو اضافه کن
        elif data == "admin:stats":
            if is_admin(user_id):
                total_users = get_users_count()
                completed_profiles = get_completed_profiles_count()
                
                stats_text = (
                    "📊 آمار کاربران:\n\n"
                    f"👥 تعداد کل کاربران: {total_users}\n"
                    f"✅ کاربران با پروفایل کامل: {completed_profiles}\n"
                    f"📈 درصد تکمیل پروفایل: {round((completed_profiles/total_users)*100, 2) if total_users > 0 else 0}%\n\n"
                    f"🕒 آخرین به‌روزرسانی: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
                )
                
                bot.edit_message_text(
                    stats_text,
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=InlineKeyboardMarkup().add(
                        InlineKeyboardButton("🔙 بازگشت", callback_data="admin:back")
                    )
                )
            bot.answer_callback_query(call.id)
            return

        elif data.startswith("admin:add_photo:"):
            if is_admin(user_id):
                choice = data.split(":")[2]
                state = get_admin_state(user_id)
                
                if state and state.get("action") == "add_product":
                    if choice == "yes":
                        state["step"] = "get_photo"
                        set_admin_state(user_id, state)
                        bot.send_message(
                            call.message.chat.id, 
                            "📸 لطفاً عکس محصول را ارسال کنید:",
                            reply_markup=InlineKeyboardMarkup().add(
                                InlineKeyboardButton("🔙 بازگشت", callback_data="admin:add_product")
                            )
                        )
                    else:
                        # ایجاد محصول بدون عکس
                        new_id = add_product({
                            "name": state["name"],
                            "price": state["price"],
                            "desc": state["desc"],
                            "post_cost": state.get("post_cost", 0),  # اضافه کردن هزینه پست
                            "code": state.get("code", f"PRD{new_id}")  # اضافه کردن کد محصول
                        })
                        
                        bot.send_message(
                            call.message.chat.id,
                            f"✅ محصول '{state['name']}' با موفقیت اضافه شد!\n\n"
                            f"نام: {state['name']}\n"
                            f"قیمت: {money(state['price'])}\n"
                            f"توضیحات: {state['desc']}",
                            reply_markup=admin_keyboard()
                        )
                        clear_admin_state(user_id)
                
                bot.answer_callback_query(call.id)
            return
                    
    except Exception as e:
        logger.error(f"Error in callback handler: {e}")
        bot.answer_callback_query(call.id, "خطایی رخ داد. دوباره تلاش کنید")

@bot.callback_query_handler(func=lambda call: call.data.startswith("prod:photo:"))
def handle_product_photo_view(call):
    """نمایش عکس محصول"""
    try:
        pid = call.data.split(":")[2]
        product = get_product(pid)
        
        if not product:
            bot.answer_callback_query(call.id, "❌ محصول یافت نشد")
            return
        
        # بررسی هر دو کلید
        photo_url = product.get("photo_url") or product.get("photo")
        
        if not photo_url:
            bot.answer_callback_query(call.id, "❌ عکس برای این محصول موجود نیست")
            return
        
        # ارسال عکس
        bot.send_photo(
            call.message.chat.id,
            photo_url,
            caption=f"📸 عکس محصول: {product.get('name', 'بدون نام')}"
        )
        bot.answer_callback_query(call.id)
        
    except Exception as e:
        logger.error(f"Error displaying product photo: {e}")
        bot.answer_callback_query(call.id, "❌ خطا در نمایش عکس")


@bot.message_handler(func=lambda message: message.from_user.id in PROFILE_FLOW)
def handle_profile_steps(message):
    try:
        user_id = message.from_user.id
        state = get_profile_state(user_id)
        
        if not state:
            return
            
        step = state["step"]
        text = message.text.strip()
        is_editing_single = state.get("editing_single_field", False)
        field_to_edit = state.get("field_to_edit", "")
        
        # پردازش بر اساس مرحله
        if step == "fullname":
            if len(text) < 3:
                bot.reply_to(message, "نام و نام خانوادگی معتبر وارد کنید: (حداقل 3 کاراکتر)", reply_markup=remove_reply_keyboard())
                return

            update_user_profile(user_id, fullname=text)

            state["profile"]["fullname"] = text
            
            if is_editing_single:
                complete_single_field_edit(message, state, user_id)
            else:
                state["step"] = "phone"
                set_profile_state(user_id, state)
                bot.reply_to(message, "شماره تماس را وارد کنید:", reply_markup=profile_step_keyboard_with_skip("phone"))
                
        elif step == "phone":
            phone = text.replace(" ", "")
            if not (phone.startswith("09") and 11 <= len(phone) <= 15) and text != "ثبت نشده":
                bot.reply_to(message, "شماره تماس معتبر نیست. دوباره ارسال کنید:", 
                           reply_markup=profile_step_keyboard_with_skip("phone"))
                return
                
            state["profile"]["phone"] = text
            
            if is_editing_single:
                complete_single_field_edit(message, state, user_id)
            else:
                state["step"] = "address"
                set_profile_state(user_id, state)
                bot.reply_to(message, "آدرس دقیق ارسال محصول را وارد کنید:", reply_markup=profile_step_keyboard_with_skip("address"))
                
        elif step == "address":
            if len(text) < 5 and text != "ثبت نشده":
                bot.reply_to(message, "آدرس خیلی کوتاه است. لطفاً کامل‌تر وارد کنید:",
                           reply_markup=profile_step_keyboard_with_skip("address"))
                return
                
            state["profile"]["address"] = text
            
            if is_editing_single:
                complete_single_field_edit(message, state, user_id)
            else:
                state["step"] = "postalcode"
                set_profile_state(user_id, state)
                bot.reply_to(message, "کد پستی را وارد کنید:", reply_markup=profile_step_keyboard_with_skip("postalcode"))
                
        elif step == "postalcode":
            if (not text.isdigit() or len(text) not in (5, 10)) and text != "ثبت نشده":
                bot.reply_to(message, "کد پستی معتبر نیست. لطفاً دوباره وارد کنید:",
                           reply_markup=profile_step_keyboard_with_skip("postalcode"))
                return
                
            state["profile"]["postalcode"] = text
            
            if is_editing_single:
                complete_single_field_edit(message, state, user_id)
            else:
                state["step"] = "email"
                set_profile_state(user_id, state)
                bot.reply_to(message, "آدرس ایمیل را وارد کنید:", reply_markup=profile_step_keyboard_with_skip("email"))
                
        elif step == "email":
            if ("@" not in text or "." not in text) and text != "ثبت نشده":
                bot.reply_to(message, "ایمیل معتبر نیست. لطفاً دوباره وارد کنید:",
                           reply_markup=profile_step_keyboard_with_skip("email"))
                return
            update_user_profile(user_id, email=text)
               
            state["profile"]["email"] = text
            
            if is_editing_single:
                complete_single_field_edit(message, state, user_id)
            else:
                # تکمیل پروفایل در حالت عادی
                profile = state["profile"]
                bot.reply_to(message, build_profile_summary(profile), reply_markup=profile_completion_keyboard())
                # حذف کاربر از جریان پروفایل
                clear_profile_state(user_id)
                    
    except Exception as e:
        logger.error(f"Error in profile handler: {e}")
        bot.reply_to(message, "خطایی رخ داد. لطفاً دوباره تلاش کنید.")
        log_error(f"Profile handler error: {str(e)}", user_id)

# ==================== توابع کمکی پنل ادمین ====================
def handle_add_product_flow(message, state):
    user_id = message.from_user.id
    step = state.get("step")
    text = message.text.strip()
    
    if step == "name":
        state["name"] = text
        state["step"] = "price"
        set_admin_state(user_id, state)
        bot.reply_to(message, "💰 لطفاً قیمت محصول را به تومان وارد کنید:")
        
    elif step == "price":
        try:
            price = int(text.replace(",", "").replace("تومان", "").strip())
            state["price"] = price
            state["step"] = "desc"
            set_admin_state(user_id, state)
            bot.reply_to(message, "📝 لطفاً توضیحات محصول را وارد کنید:")
        except ValueError:
            bot.reply_to(message, "❌ قیمت باید یک عدد باشد. لطفاً دوباره وارد کنید:")
            
    elif step == "desc":
        state["desc"] = text
        
        # ایجاد محصول جدید
        new_id = add_product({
            "name": state["name"],
            "price": state["price"],
            "post_cost": state.get("post_cost", 0),
            "description": state["desc"],
            "code": state.get("code", ""),
            "photo_id": state.get("photo_id")
        })
        
        bot.reply_to(message, 
            f"✅ محصول با موفقیت اضافه شد!\n\n"
            f"نام: {state['name']}\n"
            f"قیمت: {money(state['price'])}\n"
            f"توضیحات: {state['desc']}",
            reply_markup=admin_keyboard()
        )
        clear_admin_state(user_id)
        #log_admin_action(user_id, "add_product", f"Added product: {state['name']} - Price: {state['price']}") 

def handle_edit_product_field_flow(message, state):
    user_id = message.from_user.id
    pid = state.get("product_id")
    field = state.get("field")
    text = message.text.strip()
    
    product = get_product(pid)
    if not product:
        bot.reply_to(message, "❌ محصول مورد نظر یافت نشد.")
        clear_admin_state(user_id)
        return
        
    try:
        if field == "price":
            new_value = int(text.replace(",", "").replace("تومان", "").strip())
            update_product(pid, price=new_value)
        else:
            update_product(pid, **{field: text})
            
        field_names = {"name": "نام", "price": "قیمت", "desc": "توضیحات"}
        bot.reply_to(message, f"✅ {field_names.get(field, field)} محصول با موفقیت ویرایش شد.")
        clear_admin_state(user_id)
        log_admin_action(user_id, "edit_product", f"Edited {field} of product {pid} to: {new_value if field == 'price' else text}")
        
    except ValueError:
        bot.reply_to(message, "❌ قیمت باید یک عدد باشد. لطفاً دوباره وارد کنید:")
        log_error(f"Invalid price input: {text}", user_id)

def handle_broadcast_flow(message, state):
    user_id = message.from_user.id
    text = message.text.strip()
    
    if state.get("step") == "get_message":
        state["message"] = text
        state["step"] = "confirm"
        set_admin_state(user_id, state)
        
        keyboard = InlineKeyboardMarkup(row_width=2)
        keyboard.add(
            InlineKeyboardButton("✅ بله، ارسال کن", callback_data="admin:broadcast_confirm"),
            InlineKeyboardButton("❌ خیر، انصراف", callback_data="admin:back")
        )
        
        bot.reply_to(message, f"📢 آیا مطمئن هستید که می‌خواهید این پیام را برای همه کاربران ارسال کنید؟\n\n{text}", reply_markup=keyboard)

def handle_add_admin_flow(message, state):
    user_id = message.from_user.id
    text = message.text.strip()
    
    if state.get("step") == "get_id":
        try:
            new_admin_id = int(text)
            ADMINS[new_admin_id] = {"role": "admin", "added_by": user_id}
            bot.reply_to(message, f"✅ کاربر {new_admin_id} به عنوان ادمین اضافه شد.")
            clear_admin_state(user_id)
        except ValueError:
            bot.reply_to(message, "❌ آیدی باید عدد باشد. لطفاً دوباره وارد کنید:")

def handle_reply_support_flow(message, state):
    user_id = message.from_user.id
    text = message.text.strip()
    target_user = state.get("target_user")
    
    try:
        bot.send_message(target_user, f"📩 پاسخ پشتیبانی:\n\n{text}")
        bot.reply_to(message, f"✅ پیام به کاربر {target_user} ارسال شد.")
        clear_admin_state(user_id)
    except:
        bot.reply_to(message, "❌ ارسال پیام ناموفق بود. ممکن است کاربر ربات را بلاک کرده باشد.")
        clear_admin_state(user_id)

# ==================== پایان توابع کمکی ====================

# ==================== هندلر اصلی پنل ادمین ====================
@bot.message_handler(func=lambda message: message.from_user.id in ADMIN_FLOW)
def handle_all_admin_flows(message):
    user_id = message.from_user.id
    if not is_admin(user_id):
        return
        
    state = get_admin_state(user_id)
    if not state:
        return
        
    action = state.get("action")
    text = message.text.strip() if message.text else ""
    
    try:
        if action == "add_product":
            handle_add_product_flow(message, state)
        elif action == "edit_product_field":
            handle_edit_product_field_flow(message, state)
        elif action == "broadcast":
            handle_broadcast_flow(message, state)
        elif action == "add_admin":
            handle_add_admin_flow(message, state)
        elif action == "reply_support_message":
            handle_reply_support_flow(message, state)
            
    except Exception as e:
        logger.error(f"Error in admin flow handler: {e}")
        bot.reply_to(message, "❌ خطایی رخ داد. لطفاً دوباره تلاش کنید.")
        clear_admin_state(user_id)
        log_error(f"Admin flow error: {str(e)}", user_id)

# ==================== پایان هندلر اصلی ====================

@bot.message_handler(func=lambda message: message.from_user.id in ADMIN_FLOW and 
                   get_admin_state(message.from_user.id).get("action", "").startswith("wallet_"))
def handle_wallet_flows(message):
    user_id = message.from_user.id
    state = get_admin_state(user_id)
    action = state.get("action")
    text = message.text.strip()
    
    try:
        if action == "wallet_deposit" and state.get("step") == "get_amount":
            # پردازش افزودن موجودی
            try:
                amount = int(text)
                if amount < 10000:
                    bot.reply_to(message, "❌ حداقل مبلغ واریز ۱۰,۰۰۰ تومان است.")
                    return
                
                new_balance = update_balance(user_id, amount, "deposit", "افزایش موجودی توسط کاربر")
                bot.reply_to(message, f"✅ موجودی شما با موفقیت افزایش یافت!\n\n💰 موجودی جدید: {new_balance:,} تومان")
                clear_admin_state(user_id)
                
            except ValueError:
                bot.reply_to(message, "❌ لطفاً یک عدد معتبر وارد کنید.")
                
        elif action == "wallet_discount" and state.get("step") == "get_code":
            # پردازش کد تخفیف
            success, result = use_discount_code(user_id, text)
            if success:
                bot.reply_to(message, f"✅ کد تخفیف اعمال شد!\n\n🎫 تخفیف: {result}%")
            else:
                bot.reply_to(message, f"❌ {result}")
            clear_admin_state(user_id)
            
        elif action == "wallet_transfer" and state.get("step") == "get_details":
            # پردازش انتقال اعتبار
            try:
                parts = text.split()
                if len(parts) != 2:
                    raise ValueError
                
                target_user_id = int(parts[0])
                amount = int(parts[1])
                
                success, message_text = transfer_balance(user_id, target_user_id, amount)
                if success:
                    bot.reply_to(message, f"✅ انتقال با موفقیت انجام شد!\n\n💰 مبلغ: {amount:,} تومان")
                else:
                    bot.reply_to(message, f"❌ {message_text}")
                    
            except (ValueError, IndexError):
                bot.reply_to(message, "❌ فرمت وارد شده نامعتبر است. لطفاً به فرمت زیر وارد کنید:\n\nآیدی_کاربر مبلغ")
            
            clear_admin_state(user_id)
            
    except Exception as e:
        logger.error(f"Error in wallet flow: {e}")
        bot.reply_to(message, "❌ خطایی رخ داد. لطفاً دوباره تلاش کنید.")
        clear_admin_state(user_id)

#------------هندلر بخش ادمین برای اضافه کردن عکس به محصولات-------------
@bot.message_handler(
    content_types=['photo'], 
    func=lambda message: (
        message.from_user.id in ADMIN_FLOW and 
        get_admin_state(message.from_user.id).get("action") == "add_product" and 
        get_admin_state(message.from_user.id).get("step") == "get_photo"
    )
)
def handle_product_photo(message):
    user_id = message.from_user.id
    
    try:
        state = get_admin_state(user_id)
        
        # دریافت عکس
        file_id = message.photo[-1].file_id
        
        # ایجاد محصول جدید با عکس
        new_id = add_product({
            "name": state["name"],
            "price": state["price"],
            "desc": state["desc"],
            "post_cost": state.get("post_cost", 0),
            "code": state.get("code", f"PRD{new_id}"),
            "photo": file_id
        })
        
        bot.reply_to(
            message, 
            f"✅ محصول '{state['name']}' با عکس با موفقیت اضافه شد!\n\n"
            f"نام: {state['name']}\n"
            f"قیمت: {money(state['price'])}\n"
            f"توضیحات: {state['desc']}\n"
            f"🆔 کد محصول: {new_id}",
            reply_markup=admin_keyboard()
        )
        
        clear_admin_state(user_id)
        log_admin_action(user_id, "add_product_with_photo", f"Added product: {state['name']} with photo")
        
    except Exception as e:
        logger.error(f"Error handling product photo: {e}")
        bot.reply_to(message, "❌ خطا در پردازش عکس. لطفاً دوباره تلاش کنید.")


#--------------------ادمین پیش فرض--------------------
ADMINS[808816819] = {"role": "admin", "name": "ادمین اصلی"}

#--------------------اجرا----------------------
if __name__ == "__main__":
    logger.info("ربات در حال راه اندازی است...")
    try:
        bot.infinity_polling(skip_pending=True, timeout=30, long_polling_timeout=25)
    except Exception as e:
        logger.error(f"خطا در اجرای ربات: {e}")
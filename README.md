# 🤖 Shop Bot — Telegram Store Bot

A complete Telegram store bot written in Python using the `pyTelegramBotAPI` library.

## ✨ Features

- 🛒 **Product Management**: Add, edit, delete, and display products with photos
- 🛍️ **Shopping Cart**: Add/remove products, view total price
- 🧑🏻 **User Profile**: Complete and edit user information (name, phone, address, postal code, email)
- ❤️ **Favorites**: Save and view favorite products
- 🔍 **Search**: Search by product name, product code, or advanced search
- 💰 **Wallet**: Balance, top-up, credit transfer, discount codes
- 📩 **Support**: Send messages to admin and receive replies
- 👨‍💼 **Admin Panel**: Product management, broadcast messages, user statistics, admin management
- 📊 **JSON Storage**: Data is stored in JSON files

## 📋 Prerequisites

- Python 3.8+
- A Telegram bot (from [@BotFather](https://t.me/BotFather))

## 🚀 Installation & Run

### 1. Clone the project

```bash
git clone https://github.com/USERNAME/shop-bot.git
cd shop-bot
```

### 2. Create a virtual environment (optional but recommended)

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the bot token

Copy `.env.example` to `.env` and set your token:

```env
BOT_TOKEN=123456:ABC-DEF...
```

### 5. Run

```bash
python shop_bot.py
```

## ⚙️ Initial Setup

After running the bot, send the following commands to the admin in Telegram:

- `/init_files` — Create initial JSON files
- `/add_samples` — Add sample products
- `/add_photos` — Add photos to sample products

> **Note:** The main admin's numeric ID is defined in the code (`ADMINS[000000]`). Replace it with your own ID.

## 🗂️ Data File Structure

The bot stores data in the following JSON files (listed in `.gitignore`):

| File | Purpose |
|------|---------|
| `users.json` | User information |
| `products.json` | Products |
| `carts.json` | Shopping carts |
| `favorites.json` | Favorites |
| `wallets.json` | Wallets |
| `discount_codes.json` | Discount codes |
| `transactions.json` | Transactions |

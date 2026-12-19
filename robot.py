import telebot
from telebot.types import InlineKeyboardMarkup , InlineKeyboardButton

BOT_TOKEN = telebot.TeleBot("8350123641:AAG5GacyNpth7WfDugg3t_GYKpGiBDCcsRA")
bot = telebot.TeleBot(BOT_TOKEN)

def generate_full_keyboard():
    markup = InlineKeyboardMarkup(row_width=1)
    markup.add(
        InlineKeyboardButton("موافقم👍🏻" , callback_data = "like"),
        InlineKeyboardButton("مخالفم👎🏻" ,callback_data = "y")
    )
    numeric_buttons = [InlineKeyboardButton(str(i), callback_data=f"num_{i}") for i in range(1,9)]
    markup.row(*numeric_buttons)

    markup.add(InlineKeyboardButton("سایت پایتون استاد🌐", url="https://pythonostad.com"))

    markup.row(
        InlineKeyboardButton("گزینه  A" , callback_data="option_a"),
        InlineKeyboardButton("گزینه  B" , callback_data="option_b")
    )
    markup.add(InlineKeyboardButton("تنظیمات ⚙" , callback_data="settings"))
    return markup

@bot.message_handler(commands=['start'])
def start_message(message):
    bot.send_message(message.chat.id, "سلام! لطفا یک گزینه را انتخاب کنید",reply_markup=generate_full_keyboard())

@bot.callback_query_handler(func=lambda call: True)
def handel_callback_query(call):
    data = call.data

if data.startswith("num_"):
    bot.answer_callback_query(call.id , f"شما عدد {data.split('_')[1]} را انتخاب کردید")
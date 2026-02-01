import telebot
import random
import os
import time
from telebot import types

# ------------ CONFIG (RENDER ONLY) ------------
BOT_TOKEN = os.environ["8269028806:AAHqlP6nDvFAlojq4q66BLrhkSCBo7ni_lE"]
ADMIN_ID = int(os.environ["6582969543"])

bot = telebot.TeleBot(BOT_TOKEN)

# ------------ STORAGE ------------
authorized_users = set()

# ------------ GENERATORS ------------
def generate_number():
    return random.choice("6789") + ''.join(str(random.randint(0, 9)) for _ in range(9))

def generate_password():
    letters = ''.join(random.choice("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(5))
    digits = ''.join(str(random.randint(0, 9)) for _ in range(3))
    return letters + digits

def generate_pairs(count=5):
    return [(generate_number(), generate_password()) for _ in range(count)]

# ------------ FILE CREATOR ------------
def create_txt_file(pairs):
    filename = "text.txt"
    with open(filename, "w") as f:
        for num, pwd in pairs:
            f.write(f"{num}\n")
            f.write(f"{pwd}\n\n")
    return filename

# ------------ START ------------
@bot.message_handler(commands=["start"])
def start(message):
    uid = message.from_user.id
    markup = types.InlineKeyboardMarkup()

    if uid == ADMIN_ID:
        markup.add(types.InlineKeyboardButton("Generate File", callback_data="generate"))
        markup.add(types.InlineKeyboardButton("Admin Panel", callback_data="admin_panel"))
        bot.send_message(message.chat.id, "Welcome Admin", reply_markup=markup)

    elif uid in authorized_users:
        markup.add(types.InlineKeyboardButton("Generate File", callback_data="generate"))
        bot.send_message(message.chat.id, "You are authorized", reply_markup=markup)

    else:
        bot.send_message(message.chat.id, "You are not authorized")

# ------------ CALLBACK HANDLER ------------
@bot.callback_query_handler(func=lambda call: True)
def callbacks(call):
    uid = call.from_user.id

    # ---- GENERATE FILE ----
    if call.data == "generate":
        if uid != ADMIN_ID and uid not in authorized_users:
            bot.answer_callback_query(call.id, "Not authorized")
            return

        pairs = generate_pairs(5)
        file_path = create_txt_file(pairs)

        with open(file_path, "rb") as f:
            bot.send_document(call.message.chat.id, f)

        os.remove(file_path)
        bot.answer_callback_query(call.id, "File sent")

    # ---- ADMIN PANEL ----
    elif call.data == "admin_panel" and uid == ADMIN_ID:
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("Authorize User", callback_data="auth"))
        markup.add(types.InlineKeyboardButton("Unauthorize User", callback_data="unauth"))
        markup.add(types.InlineKeyboardButton("List Users", callback_data="list"))
        markup.add(types.InlineKeyboardButton("Back", callback_data="back"))
        bot.edit_message_text(
            "Admin Panel",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup
        )

    # ---- AUTHORIZE ----
    elif call.data == "auth" and uid == ADMIN_ID:
        bot.send_message(call.message.chat.id, "Send user ID to authorize:")
        bot.register_next_step_handler(call.message, authorize_user)

    # ---- UNAUTHORIZE ----
    elif call.data == "unauth" and uid == ADMIN_ID:
        bot.send_message(call.message.chat.id, "Send user ID to unauthorize:")
        bot.register_next_step_handler(call.message, unauthorize_user)

    # ---- LIST USERS ----
    elif call.data == "list" and uid == ADMIN_ID:
        if not authorized_users:
            bot.send_message(call.message.chat.id, "No authorized users")
        else:
            bot.send_message(
                call.message.chat.id,
                "\n".join(str(u) for u in authorized_users)
            )

    # ---- BACK ----
    elif call.data == "back":
        start(call.message)

# ------------ ADMIN FUNCTIONS ------------
def authorize_user(message):
    try:
        uid = int(message.text)
        authorized_users.add(uid)
        bot.reply_to(message, f"Authorized {uid}")
    except:
        bot.reply_to(message, "Invalid user ID")

def unauthorize_user(message):
    try:
        uid = int(message.text)
        authorized_users.discard(uid)
        bot.reply_to(message, f"Unauthorized {uid}")
    except:
        bot.reply_to(message, "Invalid user ID")

# ------------ RUN ------------
while True:
    try:
        print("Bot running on Render...")
        bot.infinity_polling()
    except Exception as e:
        print("Crash:", e)
        time.sleep(5)
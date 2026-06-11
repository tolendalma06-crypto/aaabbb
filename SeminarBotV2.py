import telebot
from telebot import types
from datetime import datetime

# ТЕЛЕГРАМ БОТ ТОКЕНІ
TOKEN = '8677343060:AAHaLkz5AehtNEcwEyWGuW44o0G8thRsz9c'  # Осы жерге өз токеніңізді қойыңыз
bot = telebot.TeleBot(TOKEN)

# СЕМИНАР МӘЛІМЕТТЕРІ (БАЗА)
ROOMS_DATA = {
    "circle": {
        "name": "🔴 Шеңбер кабинеті",
        "program": "Бағдарлама: «Сындарлы ойлауды дамыту»\nУақыты: 10:00 - 11:30",
        "teachers": [
            {"name": "Алиева Баян Саматқызы", "photo": "https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=500", "kmzh": "https://example.com/kmzh_alieva.pdf"},
            {"name": "Омаров Қанат Ерболұлы", "photo": "https://images.unsplash.com/photo-1560250097-0b93528c311a?w=500", "kmzh": "https://example.com/kmzh_omarov.pdf"}
        ]
    },
    "triangle": {
        "name": "🔺 Үшбұрыш кабинеті",
        "program": "Бағдарлама: «Цифрлық құралдарды сабақта қолдану»\nУақыты: 10:00 - 11:30",
        "teachers": [
            {"name": "Ибрагимова Аяулым", "photo": "https://images.unsplash.com/photo-1580489944761-15a19d654956?w=500", "kmzh": "https://example.com/kmzh_ibragimova.pdf"}
        ]
    },
    "square": {
        "name": "🟩 Төртбұрыш кабинеті",
        "program": "Бағдарлама: «Критериалды бағалау тиімділігі»\nУақыты: 11:45 - 13:15",
        "teachers": [
            {"name": "Серіков Болат Нұрланұлы", "photo": "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=500", "kmzh": "https://example.com/kmzh_serikov.pdf"}
        ]
    },
    "rhombus": {
        "name": "🔷 Ромб кабинеті",
        "program": "Бағдарлама: «STEAM білім беру негіздері»\nУақыты: 11:45 - 13:15",
        "teachers": [
            {"name": "Сұлтанова Динара", "photo": "https://images.unsplash.com/photo-1544005313-94ddf0286df2?w=500", "kmzh": "https://example.com/kmzh_sultanova.pdf"}
        ]
    },
    "trapezoid": {
        "name": "⏢ Трапеция кабинеті",
        "program": "Бағдарлама: «Инклюзивті білім беру тәжірибесі»\nУақыты: 14:00 - 15:30",
        "teachers": [
            {"name": "Жүнісов Марат", "photo": "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=500", "kmzh": "https://example.com/kmzh_zhunisov.pdf"}
        ]
    }
}

# БАСТЫ МӘЗІР БАТЫРМАЛАРЫ
def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("🏫 Кабинеттерді таңдау")
    btn2 = types.KeyboardButton("✍️ Семинарға кері байланыс")
    markup.add(btn1, btn2)
    return markup

# СТАРТ КОМАНДАСЫ
@bot.message_handler(commands=['start'])
def send_welcome(message):
    welcome_text = (
        "Қайырлы күн! Семинар ботына қош келдіңіз.\n\n"
        "Төмендегі мәзір арқылы кабинеттерді таңдаңыз немесе пікір қалдырыңыз."
    )
    bot.send_message(message.chat.id, welcome_text, reply_markup=main_menu())

# МӘЗІР БАТЫРМАЛАРЫН БАҚЫЛАУ
@bot.message_handler(func=lambda message: True)
def handle_text_messages(message):
    if message.text == "🏫 Кабинеттерді таңдау":
        markup = types.InlineKeyboardMarkup(row_width=1)
        for key, room in ROOMS_DATA.items():
            markup.add(types.InlineKeyboardButton(text=room["name"], callback_data=f"room_{key}"))
        bot.send_message(message.chat.id, "Кіргіңіз келетін кабинетті таңдаңыз:", reply_markup=markup)
        
    elif message.text == "✍️ Семинарға кері байланыс":
        msg = bot.send_message(message.chat.id, "Жалпы семинар туралы өз пікіріңіз бен ұсынысыңызды жазыңыз:")
        bot.register_next_step_handler(msg, save_general_feedback)

# ИНЛАЙН БАТЫРМАЛАРДЫ ӨҢДЕУ
@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    if call.data.startswith("room_"):
        room_key = call.data.split("_")[1]
        room = ROOMS_DATA[room_key]
        text = f"*{room['name']}*\n\n{room['program']}\n\n*Семинар өткізетін ұстаздар:*\n"
        markup = types.InlineKeyboardMarkup(row_width=1)
        for idx, teacher in enumerate(room["teachers"]):
            text += f"- {teacher['name']}\n"
            markup.add(types.InlineKeyboardButton(text=f"🧑‍🏫 {teacher['name']}", callback_data=f"teacher_{room_key}_{idx}"))
        markup.add(types.InlineKeyboardButton(text="⬅️ Артқа", callback_data="back_to_rooms"))
        bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=text, parse_mode="Markdown", reply_markup=markup)

    elif call.data.startswith("teacher_"):
        _, room_key, teacher_idx = call.data.split("_")
        teacher = ROOMS_DATA[room_key]["teachers"][int(teacher_idx)]
        text = f"*Ұстаз:* {teacher['name']}\n\n[📄 ҚМЖ жүктеу]({teacher['kmzh']})"
        markup = types.InlineKeyboardMarkup(row_width=1)
        markup.add(
            types.InlineKeyboardButton(text="⭐ Мұғалімге кері байланыс беру", callback_data=f"fb_{room_key}_{teacher_idx}"),
            types.InlineKeyboardButton(text="⬅️ Кабинетке қайту", callback_data=f"room_{room_key}")
        )
        try:
            bot.send_photo(call.message.chat.id, teacher["photo"], caption=text, parse_mode="Markdown", reply_markup=markup)
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except:
            bot.send_message(call.message.chat.id, text, parse_mode="Markdown", reply_markup=markup)

    elif call.data.startswith("fb_"):
        _, room_key, teacher_idx = call.data.split("_")
        teacher = ROOMS_DATA[room_key]["teachers"][int(teacher_idx)]
        msg = bot.send_message(call.message.chat.id, f"*{teacher['name']}* мұғалімге өз пікіріңізді жазыңыз:")
        bot.register_next_step_handler(msg, save_teacher_feedback, teacher['name'])

    elif call.data == "back_to_rooms":
        markup = types.InlineKeyboardMarkup(row_width=1)
        for key, room in ROOMS_DATA.items():
            markup.add(types.InlineKeyboardButton(text=room["name"], callback_data=f"room_{key}"))
        bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text="Кіргіңіз келетін кабинетті таңдаңыз:", reply_markup=markup)

# 💾 ПІКІРЛЕРДІ КОМПЬЮТЕРДЕГІ ФАЙЛҒА САҚТАУ ФУНКЦИЯЛАРЫ
def save_feedback_to_file(text_block):
    # 'a' режимі мәтінді файлдың соңына үнемі жалғап жазады. encoding='utf-8' қазақша әріптер дұрыс шығуы үшін керек.
    with open("семинар_пікірлері.txt", "a", encoding="utf-8") as file:
        file.write(text_block)

def save_general_feedback(message):
    user_feedback = message.text
    user_info = f"@{message.from_user.username}" if message.from_user.username else message.from_user.first_name
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    text_to_save = (
        f"\n=========================================\n"
        f"📅 УАҚЫТЫ: {current_time}\n"
        f"📂 ТҮРІ: Жалпы семинарға кері байланыс\n"
        f"👤 КІМНЕН: {user_info}\n"
        f"💬 ПІКІР: {user_feedback}\n"
        f"=========================================\n"
    )
    
    save_feedback_to_file(text_to_save)
    bot.send_message(message.chat.id, "Рақмет! Сіздің пікіріңіз сәтті жазылды. ❤️", reply_markup=main_menu())

def save_teacher_feedback(message, teacher_name):
    user_feedback = message.text
    user_info = f"@{message.from_user.username}" if message.from_user.username else message.from_user.first_name
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    text_to_save = (
        f"\n-----------------------------------------\n"
        f"📅 УАҚЫТЫ: {current_time}\n"
        f"🧑‍🏫 МҰҒАЛІМ: {teacher_name}\n"
        f"👤 КІМНЕН: {user_info}\n"
        f"💬 ПІКІР: {user_feedback}\n"
        f"-----------------------------------------\n"
    )
    
    save_feedback_to_file(text_to_save)
    bot.send_message(message.chat.id, f"{teacher_name} мұғалімге арналған пікіріңіз сақталды. Рақмет! ✨", reply_markup=main_menu())

print("Бот іске қосылды! Пікірлер 'семинар_пікірлері.txt' файлына түседі.")
bot.infinity_polling()

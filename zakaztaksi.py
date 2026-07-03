import telebot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardRemove

API_TOKEN = 'TOKEN'
ADMIN_CHAT_ID =  # Admin ID

bot = telebot.TeleBot(API_TOKEN)
user_data = {}

@bot.message_handler(commands=['start'])
def start(message):
    chat_id = message.chat.id
    user_data[chat_id] = {}

    markup = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.add(KeyboardButton("📱 Telefon raqamni yuborish", request_contact=True))
    bot.send_message(chat_id, "📲 Botdan foydalanish uchun telefon raqamingizni yuboring:", reply_markup=markup)

@bot.message_handler(content_types=['contact'])
def start_contact_handler(message):
    chat_id = message.chat.id
    user_data[chat_id]['phone'] = message.contact.phone_number
    show_main_menu(chat_id)

def show_main_menu(chat_id):
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    # Har bir tugma yangi qatorga joylashtirilgan
    markup.add("🚗 Mashina e'lon berish")
    markup.add("📱 Telefon e'lon berish")
    markup.add("📢 Boshqa e’lon")
    bot.send_message(chat_id, "Assalomu alaykum! 👋 O'zingizga kerakli buyruqni tanlang👇:", reply_markup=markup)

# --------- MASHINA BLOK ---------
@bot.message_handler(func=lambda msg: msg.text == "🚗 Mashina e'lon berish")
def mashina_start(message):
    chat_id = message.chat.id
    bot.send_message(
        chat_id,
        "Qanday turdagi mashina sotmoqchisiz? (Masalan: Sedan, Nexia, Jeep, Krossover):",
        reply_markup=ReplyKeyboardRemove()  # Bosh menyuni olib tashlaymiz
    )
    bot.register_next_step_handler(message, get_car_type)

def get_car_type(message):
    chat_id = message.chat.id
    user_data[chat_id]['car_type'] = message.text
    bot.send_message(chat_id, "Mashinaning rangini tanlang:", reply_markup=color_markup())

def color_markup():
    markup = InlineKeyboardMarkup(row_width=4)  # You can change the row width to organize buttons.
    colors = ["Qora", "Oq", "Ko'k", "Qizil", "Yashil", "Sariq", "Moviy", "Pushti"]
    buttons = [InlineKeyboardButton(color, callback_data=f"car_color_{color}") for color in colors]
    markup.add(*buttons)
    return markup

@bot.callback_query_handler(func=lambda call: call.data.startswith("car_color_"))
def handle_car_color(call):
    chat_id = call.message.chat.id
    color = call.data.replace("car_color_", "")
    user_data[chat_id]['color'] = color
    bot.edit_message_reply_markup(chat_id, call.message.message_id)  # Remove the inline buttons
    bot.send_message(chat_id, f"Rang: {color} tanlandi. 📸 Mashinaning rasmiga yuboring. Faqat bitta rasm:", reply_markup=ReplyKeyboardRemove())
    bot.register_next_step_handler(call.message, wait_for_photo)

def wait_for_photo(message):
    if message.content_type == 'photo':
        chat_id = message.chat.id
        user_data[chat_id]['photo'] = message.photo[-1].file_id
        bot.send_message(chat_id, "💲 Narxini kiriting:")
        bot.register_next_step_handler(message, get_price)
    else:
        bot.send_message(message.chat.id, "❗️ Iltimos, rasm yuboring.")
        bot.register_next_step_handler(message, wait_for_photo)

def get_price(message):
    chat_id = message.chat.id
    user_data[chat_id]['price'] = message.text
    bot.send_message(chat_id, "📍Siz bilan aloqa uchun telegram manzil @ (yoki telefon raqam):")
    bot.register_next_step_handler(message, get_location)

def get_location(message):
    chat_id = message.chat.id
    user_data[chat_id]['location'] = message.text
    ask_condition(chat_id)

# --------- TELEFON BLOK ---------
@bot.message_handler(func=lambda msg: msg.text == "📱 Telefon e'lon berish")
def phone_start(message):
    chat_id = message.chat.id
    bot.send_message(chat_id, "Qaysi modeldagi telefonni sotmoqchisiz? (Masalan: iPhone 13, Samsung S22):", reply_markup=ReplyKeyboardRemove())
    bot.register_next_step_handler(message, get_phone_model)

def get_phone_model(message):
    chat_id = message.chat.id
    user_data[chat_id]['phone_model'] = message.text
    get_phone_color_inline(chat_id)

def get_phone_color_inline(chat_id):
    markup = InlineKeyboardMarkup(row_width=3)
    colors = [
        "Qora", "Oq", "Ko'k", "Qizil", "Yashil", "Sariq",
        "Moviy", "Pushti", "Kulrang", "To'q qizil", "Bej", "Oltin"
    ]
    buttons = [InlineKeyboardButton(color, callback_data=f"phone_color_{color}") for color in colors]
    markup.add(*buttons)
    bot.send_message(chat_id, "📱 Telefonning rangini tanlang:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("phone_color_"))
def handle_phone_color(call):
    chat_id = call.message.chat.id
    color = call.data.replace("phone_color_", "")
    user_data[chat_id]['color'] = color
    bot.edit_message_reply_markup(chat_id, call.message.message_id)
    bot.send_message(chat_id, "📸 Telefonning rasmini yuboring. Faqat bitta rasm:", reply_markup=ReplyKeyboardRemove())
    bot.register_next_step_handler_by_chat_id(chat_id, wait_for_phone_photo)

def wait_for_phone_photo(message):
    if message.content_type == 'photo':
        chat_id = message.chat.id
        user_data[chat_id]['photo'] = message.photo[-1].file_id
        bot.send_message(chat_id, "💲 Narxini kiriting:", reply_markup=ReplyKeyboardRemove())
        bot.register_next_step_handler(message, get_price)
    else:
        bot.send_message(message.chat.id, "❗️ Iltimos, telefon rasmini yuboring.", reply_markup=ReplyKeyboardRemove())
        bot.register_next_step_handler(message, wait_for_phone_photo)

# --------- HOLAT (INLINE) ---------
def ask_condition(chat_id):
    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton("🟢 Yaxshi holat", callback_data="cond_alo"),
        InlineKeyboardButton("🛠 Remont qilingan", callback_data="cond_remont"),
        InlineKeyboardButton("🟡 Juda yaxshi holat", callback_data="cond_yaxshi")
    )
    bot.send_message(chat_id, "Holati qanday?", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("cond_"))
def handle_condition(call):
    chat_id = call.message.chat.id
    holat = call.data.replace("cond_", "")
    user_data[chat_id]['condition'] = holat
    bot.edit_message_reply_markup(chat_id, call.message.message_id)
    ask_for_comment(chat_id)

# --------- BOSHQA ELON ---------
@bot.message_handler(func=lambda msg: msg.text == "📢 Boshqa e’lon")
def other_announcement(message):
    chat_id = message.chat.id
    user_data[chat_id] = {'phone': user_data[chat_id].get('phone')}
    bot.send_message(chat_id, "📝 E’lon matnini yozing:", reply_markup=ReplyKeyboardRemove())
    bot.register_next_step_handler(message, get_other_text)

def get_other_text(message):
    chat_id = message.chat.id
    user_data[chat_id]['text'] = message.text
    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton("📸 Xa", callback_data="other_yes_photo"),
        InlineKeyboardButton("⏭ Yo‘q", callback_data="other_no_photo")
    )
    bot.send_message(chat_id, "📸 Rasm yuborasizmi?", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data in ["other_yes_photo", "other_no_photo"])
def handle_other_photo_choice(call):
    chat_id = call.message.chat.id
    bot.edit_message_text("📸 Rasm yuborasizmi?", chat_id, call.message.message_id)
    if call.data == "other_yes_photo":
        bot.send_message(chat_id, "📸 Iltimos, rasm yuboring:")
        bot.register_next_step_handler_by_chat_id(chat_id, get_other_photo)
    else:
        user_data[chat_id]['photo'] = None
        ask_for_comment(chat_id)

def get_other_photo(message):
    if message.content_type == 'photo':
        chat_id = message.chat.id
        user_data[chat_id]['photo'] = message.photo[-1].file_id
        ask_for_comment(chat_id)
    else:
        bot.send_message(message.chat.id, "❗️ Iltimos, rasm yuboring.")
        bot.register_next_step_handler(message, get_other_photo)

# --------- IZOH & YUBORISH ---------
def ask_for_comment(chat_id):
    bot.send_message(chat_id, "📝 Izoh qoldirasizmi? (yo‘q bo‘lsa 'yo‘q' deb yozing):")
    bot.register_next_step_handler_by_chat_id(chat_id, get_comment)

def get_comment(message):
    chat_id = message.chat.id
    user_data[chat_id]['comment'] = message.text
    if 'car_type' in user_data[chat_id]:
        send_to_admin_mashina(chat_id)
    elif 'phone_model' in user_data[chat_id]:
        send_to_admin_phone(chat_id)
    else:
        send_to_admin_other(chat_id)

def send_to_admin_mashina(chat_id):
    data = user_data[chat_id]
    caption = (
        f"🚗 Mashina e'loni\n"
        f"🛻 Turi: {data.get('car_type')}\n"
        f"🎨 Rang: {data.get('color')}\n"
        f"💲 Narx: {data.get('price')}\n"
        f"📍 Manzil: {data.get('location')}\n"
        f"📞 Telefon: {data.get('phone')}\n"
        f"🧾 Holat: {data.get('condition')}\n"
        f"📝 Izoh: {data.get('comment')}"
    )
    bot.send_message(chat_id, "✅ E’loningiz yuborildi.", reply_markup=ReplyKeyboardRemove())
    bot.send_photo(ADMIN_CHAT_ID, data.get('photo'), caption=caption)

def send_to_admin_phone(chat_id):
    data = user_data[chat_id]
    caption = (
        f"📱 Telefon e’loni\n"
        f"📦 Model: {data.get('phone_model')}\n"
        f"🎨 Rang: {data.get('color')}\n"
        f"💲 Narx: {data.get('price')}\n"
        f"📍 Manzil: {data.get('location')}\n"
        f"📞 Telefon: {data.get('phone')}\n"
        f"🧾 Holat: {data.get('condition')}\n"
        f"📝 Izoh: {data.get('comment')}"
    )
    bot.send_message(chat_id, "✅ Telefon e’loningiz yuborildi.", reply_markup=ReplyKeyboardRemove())
    bot.send_photo(ADMIN_CHAT_ID, data.get('photo'), caption=caption)

def send_to_admin_other(chat_id):
    data = user_data[chat_id]
    caption = (
        f"📢 Boshqa e’lon\n"
        f"📝 Tavsif: {data.get('text')}\n"
        f"📞 Telefon: {data.get('phone')}\n"
        f"🗒 Izoh: {data.get('comment')}"
    )
    bot.send_message(chat_id, "✅ E’lon yuborildi.", reply_markup=ReplyKeyboardRemove())
    if data.get('photo'):
        bot.send_photo(ADMIN_CHAT_ID, data['photo'], caption=caption)
    else:
        bot.send_message(ADMIN_CHAT_ID, caption)

# --------- POLLING ---------
bot.infinity_polling()

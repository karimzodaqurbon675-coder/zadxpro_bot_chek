import telebot
import requests
import time
from datetime import datetime, timezone
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# 1. ТОКЕН ВА ТАНЗИМОТ
BOT_TOKEN = "8791038778:AAEX5rqW_64nn-RBtMAhfrGviPF9XNYbq7M"
bot = telebot.TeleBot(BOT_TOKEN)

# МАҲДУДИЯТ: Танҳо дар ҳамин гурӯҳ кор мекунад
ALLOWED_GROUP_ID = -1003316885286 

API_INFO_URL = "https://info-ob49.onrender.com/api/account/"

REQUIRED_CHATS = [
    {"id": "@zadxproooo", "name": "Канал 1", "url": "https://t.me/zadxproooo"},
    {"id": "@zadxprootziv", "name": "Канал 2", "url": "https://t.me/zadxprootziv"},
    {"id": "@groupzadxpro", "name": "Гуруҳи мо", "url": "https://t.me/groupzadxpro"}
]

ALL_REGIONS = ["ru", "sg", "ind", "br", "me", "us", "id", "pk", "bd", "cis", "tw", "vn", "th"]

# --- ФУНКСИЯҲОИ ТЕХНИКӢ ---

def format_date(unix_timestamp):
    try:
        if not unix_timestamp or int(unix_timestamp) == 0: return "Маълумот нест"
        return datetime.fromtimestamp(int(unix_timestamp), tz=timezone.utc).strftime('%d.%m.%Y %H:%M')
    except: return "Маълумот нест"

def get_not_subscribed(user_id):
    not_joined = []
    for chat in REQUIRED_CHATS:
        try:
            member = bot.get_chat_member(chat['id'], user_id)
            if member.status not in ['member', 'administrator', 'creator']:
                not_joined.append(chat)
        except: not_joined.append(chat)
    return not_joined

def get_ff_player(player_id, regions):
    for reg in regions:
        try:
            r = requests.get(API_INFO_URL, params={"uid": player_id, "region": reg}, timeout=12)
            if r.status_code == 200:
                data = r.json()
                if data.get("basicInfo", {}).get("nickname"): return data, reg.upper()
        except: continue
    return None, None

def get_help_text():
    return (
        "📜 **ДАСТУРАМАЛИ КОМАНДАҲО:**\n\n"
        "👉 `/check ID` - Тафтиши акант (Ҳама маълумот)\n"
        "👉 `/help` ё `/` - Дидани командаҳо\n\n"
        "⚠️ *Бот танҳо дар ҳамин гурӯҳ кор мекунад!*"
    )

# --- ҲЕНДЛЕРҲО ---

@bot.message_handler(content_types=['new_chat_members'])
def welcome_new_member(message):
    if message.chat.id != ALLOWED_GROUP_ID: return
    for new_user in message.new_chat_members:
        if new_user.id == bot.get_me().id: continue
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton(text="КОМАНДАҲО 📜", callback_data="show_help"))
        bot.send_message(message.chat.id, f"Ассалому алейкум, {new_user.first_name}! 👋\nХуш омадед. Барои дидани командаҳо тугмаро пахш кунед.", reply_markup=markup)

@bot.message_handler(commands=['help'])
@bot.message_handler(func=lambda m: m.text == "/" and m.chat.id == ALLOWED_GROUP_ID)
def help_handler(message):
    bot.reply_to(message, get_help_text(), parse_mode="Markdown")

@bot.message_handler(func=lambda message: message.chat.type == 'private' and message.text == '/start')
def start_private(message):
    not_joined = get_not_subscribed(message.from_user.id)
    if not_joined:
        markup = InlineKeyboardMarkup()
        for chat in not_joined:
            markup.add(InlineKeyboardButton(text=f"➕ {chat['name']}", url=chat['url']))
        markup.add(InlineKeyboardButton(text="САНЧИШ ОБУНА 🔄", callback_data="check_sub"))
        bot.send_message(message.chat.id, "🛑 Аввал ба каналҳо обуна шавед:", reply_markup=markup)
    else:
        bot.send_message(message.chat.id, "✅ Шумо обуна ҳастед! Ботро дар гурӯҳ истифода баред.")

@bot.message_handler(commands=['check'])
def check_id_command(message):
    if message.chat.id != ALLOWED_GROUP_ID: return 

    if get_not_subscribed(message.from_user.id):
        bot.reply_to(message, "❌ Аввал ба каналҳо обуна шавед! (Дар личка /start нависед)")
        return

    args = message.text.split()[1:]
    if not args:
        bot.reply_to(message, "❓ Намуна: `/check 8898233939`", parse_mode="Markdown")
        return

    player_id = args[-1]
    wait_msg = bot.reply_to(message, f"📡 **Ҷустуҷӯ:** `{player_id}`...")

    data, region = get_ff_player(player_id, ALL_REGIONS)
    if not data:
        bot.edit_message_text(f"❌ ID ёфт нашуд!", message.chat.id, wait_msg.message_id)
        return

    # МАЪЛУМОТИ ПУРРА (FULL)
    b = data.get("basicInfo", {})
    s = data.get("socialInfo", {})
    c = data.get("clanBasicInfo", {})
    cr = data.get("creditScoreInfo", {})
    
    last_log = int(b.get("lastLoginAt", 0))
    days_off = (time.time() - last_log) / 86400 if last_log > 0 else 0
    score = cr.get('creditScore', 100)

    text = (
        f"📂 **МАЪЛУМОТИ ПУРРАИ АККАУНТ**\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 **Никнейм:** `{b.get('nickname','?')}`\n"
        f"🆔 **ID:** `{player_id}`\n"
        f"🌍 **Регион:** `{region}`\n"
        f"🛡️ **Статус:** {'🔴 ОФЛАЙН' if days_off > 60 else '🟢 ФАЪОЛ'}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"📊 **Сатҳ (Level):** `{b.get('level','?')}`\n"
        f"📈 **Таҷриба (Exp):** `{b.get('exp','?')}`\n"
        f"❤️ **Лайкҳо:** `{b.get('liked',0)}`\n"
        f"🏆 **Ранг (Rank):** `{b.get('rank', '?')}`\n"
        f"📉 **Кредит:** `{score}/100`\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🏰 **Клан:** `{c.get('clanName','Нест')}`\n"
        f"🆔 **ID Клан:** `{c.get('clanId','0')}`\n"
        f"🎖️ **Сатҳи Клан:** `{c.get('clanLevel','?')}`\n"
        f"👥 **Аъзоёни Клан:** `{c.get('memberNum','?')}/{c.get('capacity','?')}`\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🕒 **Охирин бор:** `{format_date(last_log)}`\n"
        f"📅 **Сохта шуд:** `{format_date(b.get('createTime', 0))}`\n"
        f"⏳ **Офлайн:** `{int(days_off)} рӯз`\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"💬 **Оми (Bio):** `_{s.get('signature','Холӣ')}_`\n"
        f"🌐 **Забон:** `{s.get('language','?')}`\n"
        f"━━━━━━━━━━━━━━━━━━━━"
    )

    bot.edit_message_text(text, message.chat.id, wait_msg.message_id, parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: call.data in ["show_help", "check_sub"])
def callback_handler(call):
    if call.data == "show_help":
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, get_help_text(), parse_mode="Markdown")
    elif call.data == "check_sub":
        if not get_not_subscribed(call.from_user.id):
            bot.edit_message_text("✅ Обуна тасдиқ шуд!", call.message.chat.id, call.message.message_id)
        else:
            bot.answer_callback_query(call.id, "❌ Ҳанӯз обуна нашудаӣ!", show_alert=True)

print(f"🚀 Бот бо МАЪЛУМОТИ ПУРРА ва МАҲДУДИЯТ фаъол шуд!")
bot.infinity_polling()

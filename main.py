import telebot
import requests
import re
from telebot import types

bot = telebot.TeleBot("8387562467:AAFvWwRfWP8dxSQsGZickaJ94t6s-1liVnA")
API_URL = "https://leakosintapi.com/"
API_TOKEN = "5221650154:D9g4M7Ti"
IP_API_URL = "https://api.2ip.io/{ip}?token=d759ozcvq5cgzl1w"
YANDEX_MAPS_URL = "https://static-maps.yandex.ru/1.x/"
CHANNEL_ID = -1003277707197
CHANNEL_LINK = "https://t.me/+EUs_RMUz9EtlMGE0"

report_cache = {}

def split_text(text, max_length=4000):
    parts = []
    while len(text) > max_length:
        split_pos = text[:max_length].rfind('\n')
        if split_pos == -1:
            split_pos = max_length
        parts.append(text[:split_pos])
        text = text[split_pos:].lstrip('\n')
    parts.append(text)
    return parts

def is_valid_ip(ip):
    ip_pattern = re.compile(r'^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$')
    if ip_pattern.match(ip):
        return True
    
    ipv6_pattern = re.compile(r'^(([0-9a-fA-F]{1,4}:){7,7}[0-9a-fA-F]{1,4}|([0-9a-fA-F]{1,4}:){1,7}:|([0-9a-fA-F]{1,4}:){1,6}:[0-9a-fA-F]{1,4}|([0-9a-fA-F]{1,4}:){1,5}(:[0-9a-fA-F]{1,4}){1,2}|([0-9a-fA-F]{1,4}:){1,4}(:[0-9a-fA-F]{1,4}){1,3}|([0-9a-fA-F]{1,4}:){1,3}(:[0-9a-fA-F]{1,4}){1,4}|([0-9a-fA-F]{1,4}:){1,2}(:[0-9a-fA-F]{1,4}){1,5}|[0-9a-fA-F]{1,4}:((:[0-9a-fA-F]{1,4}){1,6})|:((:[0-9a-fA-F]{1,4}){1,7}|:)|fe80:(:[0-9a-fA-F]{0,4}){0,4}%[0-9a-zA-Z]{1,}|::(ffff(:0{1,4}){0,1}:){0,1}((25[0-5]|(2[0-4]|1{0,1}[0-9]){0,1}[0-9])\.){3,3}(25[0-5]|(2[0-4]|1{0,1}[0-9]){0,1}[0-9])|([0-9a-fA-F]{1,4}:){1,4}:((25[0-5]|(2[0-4]|1{0,1}[0-9]){0,1}[0-9])\.){3,3}(25[0-5]|(2[0-4]|1{0,1}[0-9]){0,1}[0-9]))$')
    if ipv6_pattern.match(ip):
        return True
    
    return False

def check_member(user_id):
    try:
        member = bot.get_chat_member(CHANNEL_ID, user_id)
        return member.status in ['administrator', 'creator', 'member']
    except:
        return False

def get_ip_info(ip):
    try:
        response = requests.get(IP_API_URL.format(ip=ip), timeout=10)
        return response.json()
    except:
        return None

def get_yandex_map(lat, lon, zoom=12):
    try:
        params = {
            'll': f'{lon},{lat}',
            'z': zoom,
            'l': 'map',
            'size': '650,450'
        }
        response = requests.get(YANDEX_MAPS_URL, params=params, timeout=10)
        return response.content if response.status_code == 200 else None
    except:
        return None

def process_search(query, user_id):
    try:
        data = {
            "token": API_TOKEN,
            "request": query,
            "limit": 100,
            "lang": "ru",
            "type": "json"
        }
        response = requests.post(API_URL, json=data, timeout=10)
        return response.json()
    except:
        return None

def format_info(search_data, ip_info):
    if not search_data:
        return ["Нет данных"]
    
    base_text = "🔍 <b>Результаты поиска:</b>\n\n"
    
    if ip_info:
        base_text += "🌐 <b>IP информация:</b>\n"
        base_text += f"├─<b>IP:</b> <code>{ip_info.get('ip', 'N/A')}</code>\n"
        base_text += f"├─<b>Город:</b> <code>{ip_info.get('city', 'N/A')}</code>\n"
        base_text += f"├─<b>Регион:</b> <code>{ip_info.get('region', 'N/A')}</code>\n"
        base_text += f"├─<b>Страна:</b> <code>{ip_info.get('country', 'N/A')} {ip_info.get('emoji', '')}</code>\n"
        base_text += f"├─<b>Координаты:</b> <code>{ip_info.get('lat', 'N/A')}, {ip_info.get('lon', 'N/A')}</code>\n"
        base_text += f"├─<b>Часовой пояс:</b> <code>{ip_info.get('timezone', 'N/A')}</code>\n"
        base_text += f"└─<b>Провайдер:</b> <code>{ip_info.get('asn', {}).get('name', 'N/A')}</code>\n\n"
    
    list_data = search_data.get("List", {})
    
    if not list_data or (len(list_data) == 1 and "No results found" in list_data):
        return [base_text + "📊 <b>Данные с сервера:</b>\n└─<b>Нет данных</b> <code>для этого запроса</code>\n"]
    
    all_parts = []
    current_part = base_text + "📊 <b>Данные с сервера:</b>\n"
    
    for db_name, db_data in list_data.items():
        if db_name == "No results found":
            continue
        
        db_text = f"\n📁 <b>{db_name}:</b>\n"
        
        if "InfoLeak" in db_data:
            db_text += f"└─<b>Информация:</b> <code>{db_data['InfoLeak']}</code>\n"
        
        if "Data" in db_data and db_data["Data"]:
            for item_idx, item in enumerate(db_data["Data"]):
                if item_idx > 1:
                    db_text += "└─<b>...</b> <code>еще данные</code>\n"
                    break
                
                item_keys = list(item.keys())
                for idx, key in enumerate(item_keys):
                    if idx > 3:
                        db_text += "└─<b>...</b> <code>еще поля</code>\n"
                        break
                    
                    value = str(item[key])[:100]
                    if idx == len(item_keys) - 1 or idx == 3:
                        prefix = "└─"
                    else:
                        prefix = "├─"
                    
                    db_text += f"{prefix}<b>{key}:</b> <code>{value}</code>\n"
        
        if len(current_part + db_text) > 3500:
            all_parts.append(current_part)
            current_part = db_text
        else:
            current_part += db_text
    
    if current_part:
        all_parts.append(current_part)
    
    if not all_parts:
        all_parts = [base_text + "📊 <b>Данные с сервера:</b>\n└─<b>Нет данных</b> <code>для этого запроса</code>\n"]
    
    return all_parts

@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    if not check_member(user_id):
        show_subscription_menu(message)
    else:
        show_main_menu(message)

def show_subscription_menu(message):
    markup = types.InlineKeyboardMarkup()
    btn1 = types.InlineKeyboardButton("Подписаться", url=CHANNEL_LINK)
    btn2 = types.InlineKeyboardButton("Проверить", callback_data="check_subscription")
    markup.add(btn1, btn2)
    bot.send_message(message.chat.id, "`Для того что бы пользоваться ботом, вам нужно быть подписанным на канал!`", parse_mode='Markdown', reply_markup=markup)

def show_main_menu(message):
    menu_text = """<b><i>Функции поиска предоставлены ниже</i></b>.

👤<b>Личность</b>:
┣ <code>Навальный Алексей Анатольевич</code>
┣ <code>Навальный Алексей</code>
┗ <code>Навальный</code>

📱<b>Контакты</b>:
┣ <code>+79998887777</code>
┣ <code>79998887777</code>
┗ <code>89998887777</code>

✉️<b>Почта</b>:
┣ <code>onion@gmail.com</code>
┣ <code>onion@mail.ru</code>
┗ <code>onion@outlook.com</code>

📟<b>Социальные сети</b>:
┣ <code>vk.com/id1</code>
┣ <code>tiktok.com/@root_sql</code>
┗ <code>ok.ru/profile/58460</code>

🚗<b>Транспорт</b>:
┣ <code>В395ОК199</code>
┣ <code>XTA211440C5106924</code>
┗ <code>A777AA07</code>

📄<b>Документы</b>:
┣ <code>1234567890</code> – <b>паспорт</b>
┣ <code>12345678901</code> – <b>СНИЛС</b>
┗ <code>123456789012</code> – <b>ИНН</b>

🌐<b>Геолокация</b>:
┗ <code>8.8.8.8</code>
"""
    bot.send_message(message.chat.id, menu_text, parse_mode='HTML')

@bot.callback_query_handler(func=lambda call: call.data == "check_subscription")
def check_subscription_callback(call):
    if not check_member(call.from_user.id):
        bot.answer_callback_query(call.id, "Вы ещё не подписаны!")
        show_subscription_menu(call.message)
    else:
        bot.answer_callback_query(call.id, "Проверка прошла успешно!")
        show_main_menu(call.message)

@bot.message_handler(func=lambda message: True)
def handle_search(message):
    user_id = message.from_user.id
    if not check_member(user_id):
        show_subscription_menu(message)
        return
    
    query = message.text.strip()
    
    if not query:
        return
    
    bot.send_chat_action(message.chat.id, 'typing')
    
    ip_info = None
    search_data = None
    
    if is_valid_ip(query):
        ip_info = get_ip_info(query)
    
    search_data = process_search(query, user_id)
    
    text_parts = format_info(search_data, ip_info)
    
    report_id = f"{user_id}_{len(report_cache)}"
    report_cache[report_id] = {
        "parts": text_parts,
        "current_page": 0,
        "query": query
    }
    
    if ip_info and 'lat' in ip_info and 'lon' in ip_info:
        map_image = get_yandex_map(ip_info['lat'], ip_info['lon'])
        
        if map_image:
            markup = create_pagination_markup(report_id, 0, len(text_parts))
            
            try:
                bot.send_photo(
                    chat_id=message.chat.id,
                    photo=map_image,
                    caption=text_parts[0],
                    parse_mode='HTML',
                    reply_markup=markup
                )
            except:
                clean_caption = text_parts[0].replace('<b>', '').replace('</b>', '').replace('<code>', '').replace('</code>', '')
                bot.send_photo(
                    chat_id=message.chat.id,
                    photo=map_image,
                    caption=clean_caption[:1024],
                    reply_markup=markup
                )
        else:
            markup = create_pagination_markup(report_id, 0, len(text_parts))
            
            try:
                bot.send_message(
                    chat_id=message.chat.id,
                    text=text_parts[0],
                    parse_mode='HTML',
                    reply_markup=markup
                )
            except:
                clean_text = text_parts[0].replace('<b>', '').replace('</b>', '').replace('<code>', '').replace('</code>', '')
                bot.send_message(
                    chat_id=message.chat.id,
                    text=clean_text,
                    reply_markup=markup
                )
    else:
        markup = create_pagination_markup(report_id, 0, len(text_parts))
        
        try:
            bot.send_message(
                chat_id=message.chat.id,
                text=text_parts[0],
                parse_mode='HTML',
                reply_markup=markup
            )
        except:
            clean_text = text_parts[0].replace('<b>', '').replace('</b>', '').replace('<code>', '').replace('</code>', '')
            bot.send_message(
                chat_id=message.chat.id,
                text=clean_text,
                reply_markup=markup
            )

def create_pagination_markup(report_id, current_page, total_pages):
    markup = types.InlineKeyboardMarkup(row_width=3)
    
    if total_pages > 1:
        prev_btn = types.InlineKeyboardButton("◀️", callback_data=f"prev_{report_id}")
        page_btn = types.InlineKeyboardButton(f"{current_page + 1}/{total_pages}", callback_data="page")
        next_btn = types.InlineKeyboardButton("▶️", callback_data=f"next_{report_id}")
        markup.add(prev_btn, page_btn, next_btn)
    
    menu_btn = types.InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")
    markup.add(menu_btn)
    
    return markup

@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    if call.data == "main_menu":
        show_main_menu(call.message)
        bot.answer_callback_query(call.id)
        return
    
    if call.data.startswith("prev_") or call.data.startswith("next_"):
        action, report_id = call.data.split("_", 1)
        
        if report_id not in report_cache:
            bot.answer_callback_query(call.id, "Результаты устарели")
            return
        
        report_info = report_cache[report_id]
        current_page = report_info["current_page"]
        
        if action == "prev":
            new_page = (current_page - 1) % len(report_info["parts"])
        else:
            new_page = (current_page + 1) % len(report_info["parts"])
        
        report_info["current_page"] = new_page
        
        markup = create_pagination_markup(report_id, new_page, len(report_info["parts"]))
        
        if call.message.photo:
            try:
                bot.edit_message_caption(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    caption=report_info["parts"][new_page],
                    parse_mode='HTML',
                    reply_markup=markup
                )
            except:
                clean_caption = report_info["parts"][new_page].replace('<b>', '').replace('</b>', '').replace('<code>', '').replace('</code>', '')
                bot.edit_message_caption(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    caption=clean_caption[:1024],
                    reply_markup=markup
                )
        else:
            try:
                bot.edit_message_text(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=report_info["parts"][new_page],
                    parse_mode='HTML',
                    reply_markup=markup
                )
            except:
                clean_text = report_info["parts"][new_page].replace('<b>', '').replace('</b>', '').replace('<code>', '').replace('</code>', '')
                bot.edit_message_text(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=clean_text,
                    reply_markup=markup
                )
        
        bot.answer_callback_query(call.id)
        return
    
    bot.answer_callback_query(call.id)

bot.polling(none_stop=True)

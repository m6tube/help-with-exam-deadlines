import telebot
from telebot import types
from config import BOT_TOKEN
from models.user_data import UserDataManager, UserData, UserSettings
from models.schedule import Schedule, Exam
from parsers.excel_parser import ExcelParser
from parsers.word_parser import WordParser
from utils.helpers import format_exams_message, split_long_message, get_days_text
import os

try:
    from config import BOT_TOKEN
except ImportError:
    BOT_TOKEN = os.getenv('BOT_TOKEN', 'Вставьте ваш токен')

from models.user_data import UserDataManager, UserData, UserSettings
from models.schedule import Schedule, Exam
from parsers.excel_parser import ExcelParser
from parsers.word_parser import WordParser
from utils.helpers import format_exams_message, split_long_message, get_days_text

bot = telebot.TeleBot(BOT_TOKEN)
user_manager = UserDataManager()
excel_parser = ExcelParser()
word_parser = WordParser()

from .scheduler import get_upcoming_exams

@bot.message_handler(commands=['start'])
def start_handler(message):
    welcome_text = '''
🤖 <b>Приветствую в боте для поиска расписания экзаменов!</b>

📋 <b>Как работать с ботом:</b>
1. Пришлите Excel или Word файл с расписанием
2. Введите номер вашей группы
3. Получите расписание экзаменов для вашей группы

🎯 <b>Новые возможности:</b>
• Просмотр расписания для всех групп
• Удобная навигация по кнопкам
• Поиск по группам
• Удобный формат вывода

⚙️ <b>Управление:</b>
/start - главное меню
/groups - выбрать группу
/all_groups - все группы
/my_schedule - мое расписание

<b>Пришлите файл чтобы начать!</b>
    '''
    bot.send_message(message.chat.id, welcome_text, parse_mode='HTML')
    main_menu(message)

@bot.message_handler(commands=['help'])
def help_handler(message):
    help_text = '''
📖 <b>Помощь по боту</b>

<b>Основные команды:</b>
/start - главное меню
/help - эта справка
/my_schedule - мое расписание
/groups - выбрать группу
/all_groups - все группы

<b>Напоминания:</b>
/reminders - управление напоминаниями
/tomorrow - экзамены на завтра
/week - экзамены на неделю

<b>Кнопки управления:</b>
📅 Моё расписание - ваша группа
👥 Все группы - все группы
🔍 Выбрать группу - сменить группу
🔔 Напоминания - управление уведомлениями
📅 Завтра - экзамены на завтра
⬅️ Назад - вернуться назад

<b>Как использовать:</b>
1. Пришлите файл с расписанием
2. Выберите свою группу
3. Используйте кнопки для навигации
4. Настройте напоминания
    '''
    bot.send_message(message.chat.id, help_text, parse_mode='HTML')

@bot.message_handler(commands=['my_schedule'])
def my_schedule_handler(message):
    user_data = user_manager.get_user_data(message.chat.id)
    if not user_data or not user_data.settings.user_group:
        bot.send_message(message.chat.id, "❌ Сначала пришлите файл и укажите группу!")
        return
    
    schedule = Schedule(user_data.schedule_data)
    group_exams = schedule.get_exams_by_group(user_data.settings.user_group)
    
    if not group_exams:
        bot.send_message(message.chat.id, f"❌ Для группы {user_data.settings.user_group} не найдено экзаменов")
        return
    
    message_text = format_exams_message(group_exams, f"Расписание для группы {user_data.settings.user_group}")
    
    for part in split_long_message(message_text):
        bot.send_message(message.chat.id, part, parse_mode='HTML')

@bot.message_handler(commands=['groups'])
def groups_handler(message):
    user_data = user_manager.get_user_data(message.chat.id)
    if not user_data or not user_data.schedule_data:
        bot.send_message(message.chat.id, "❌ Сначала загрузите файл с расписанием!")
        return
    
    schedule = Schedule(user_data.schedule_data)
    groups = schedule.get_available_groups()
    
    if not groups:
        bot.send_message(message.chat.id, "❌ Группы не найдены в расписании")
        return
    
    markup = types.ReplyKeyboardMarkup(row_width=4, resize_keyboard=True)
    
    row = []
    for group in sorted(groups, key=int):
        if len(row) == 4:
            markup.row(*row)
            row = []
        row.append(types.KeyboardButton(group))
    
    if row:
        markup.row(*row)
    
    markup.row(types.KeyboardButton("⬅️ Назад"))
    
    bot.send_message(message.chat.id, 
                   "👥 <b>Выберите группу для просмотра расписания:</b>", 
                   parse_mode='HTML', 
                   reply_markup=markup)

@bot.message_handler(commands=['change_group'])
def change_group_handler(message):
    groups_handler(message)

@bot.message_handler(commands=['all_groups'])
def all_groups_handler(message):
    user_data = user_manager.get_user_data(message.chat.id)
    if not user_data or not user_data.schedule_data:
        bot.send_message(message.chat.id, "❌ Сначала загрузите файл с расписанием!")
        return
    
    schedule = Schedule(user_data.schedule_data)
    all_groups = schedule.get_available_groups()
    
    if not all_groups:
        bot.send_message(message.chat.id, "❌ Группы не найдены в расписании")
        return
    
    response = "📅 <b>Расписание для всех групп:</b>\n\n"
    
    for group in sorted(all_groups, key=int):
        group_exams = schedule.get_exams_by_group(group)
        if group_exams:
            response += f"<b>🎯 Группа {group}:</b>\n"
            for exam in group_exams:
                response += f"• {exam.subject} - {exam.date}"
                if exam.time:
                    response += f" в {exam.time}"
                if exam.cabinet:
                    response += f" (каб. {exam.cabinet})"
                response += "\n"
            response += "─" * 30 + "\n\n"
    
    if len(response) > 4000:
        parts = split_long_message(response)
        for part in parts:
            bot.send_message(message.chat.id, part, parse_mode='HTML')
    else:
        bot.send_message(message.chat.id, response, parse_mode='HTML')

@bot.message_handler(content_types=['document'])
def document_handler(message):
    try:
        if not message.document or not message.document.file_name:
            bot.send_message(message.chat.id, "❌ Файл не распознан")
            return
            
        file_name = message.document.file_name.lower()
        
        if file_name.endswith(('.xlsx', '.xls')):
            process_excel_file(message)
        elif file_name.endswith(('.docx', '.doc')):
            process_word_file(message)
        else:
            bot.send_message(message.chat.id, 
                            "❌ Пожалуйста, пришлите Excel (.xlsx, .xls) или Word (.docx, .doc) файл")
    except Exception as e:
        error_message = f"❌ <b>ОШИБКА ПРИ ЗАГРУЗКЕ ФАЙЛА:</b>\n<code>{str(e)}</code>"
        bot.send_message(message.chat.id, error_message, parse_mode='HTML')

def process_excel_file(message):
    try:
        bot.send_message(message.chat.id, "📥 Excel файл получен! Обрабатываю...")
        
        file_info = bot.get_file(message.document.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        exams = excel_parser.parse(downloaded_file)
        
        if not exams:
            bot.send_message(message.chat.id, "❌ Не удалось распарсить данные из Excel файла")
            return
        
        save_user_data(message.chat.id, exams, message.document.file_name)
        
        schedule = Schedule(exams)
        groups = schedule.get_available_groups()
        groups_text = ", ".join(sorted(groups, key=int))
        
        bot.send_message(message.chat.id, 
                       f"✅ <b>Файл успешно загружен!</b>\n\n"
                       f"📋 <b>Найдены группы:</b>\n<code>{groups_text}</code>\n\n"
                       f"Введите номер вашей группы:", 
                       parse_mode='HTML')
        bot.register_next_step_handler(message, process_group_input)
        
    except Exception as e:
        error_message = f"❌ <b>ОШИБКА ПРИ ОБРАБОТКЕ EXCEL ФАЙЛА:</b>\n<code>{str(e)}</code>"
        bot.send_message(message.chat.id, error_message, parse_mode='HTML')

def process_word_file(message):
    try:
        file_extension = '.docx' if message.document.file_name.lower().endswith('.docx') else '.doc'
        bot.send_message(message.chat.id, f"📥 Word файл ({file_extension}) получен! Обрабатываю...")
        
        file_info = bot.get_file(message.document.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        exams = word_parser.parse(downloaded_file, file_extension)
        
        if not exams:
            raise ValueError("Не найдено данных расписания в файле")
        
        save_user_data(message.chat.id, exams, message.document.file_name)
        
        schedule = Schedule(exams)
        groups = schedule.get_available_groups()
        groups_text = ", ".join(sorted(groups, key=lambda x: int(x) if x.isdigit() else x))
        
        bot.send_message(message.chat.id, 
                       f"✅ <b>Файл успешно загружен!</b>\n\n"
                       f"📋 <b>Найдены группы:</b>\n<code>{groups_text}</code>\n\n"
                       f"Введите номер вашей группы:", 
                       parse_mode='HTML')
        bot.register_next_step_handler(message, process_group_input)
        
    except Exception as e:
        error_message = f"❌ <b>ОШИБКА ПРИ ОБРАБОТКЕ ФАЙЛА:</b>\n{str(e)}"
        bot.send_message(message.chat.id, error_message, parse_mode='HTML')

def process_group_input(message):
    try:
        if not message.text:
            bot.send_message(message.chat.id, "❌ Не получен текст сообщения")
            return
            
        group_number = message.text.strip()
        
        user_data = user_manager.get_user_data(message.chat.id)
        if not user_data:
            bot.send_message(message.chat.id, "❌ Сначала загрузите файл с расписанием!")
            return
        
        available_groups = user_data.available_groups
        if group_number not in available_groups:
            bot.send_message(message.chat.id, 
                           f"❌ Группа {group_number} не найдена. Доступные группы: {', '.join(available_groups)}")
            return
        
        user_data.settings.user_group = group_number
        user_manager.set_user_data(message.chat.id, user_data)
        
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.row(types.KeyboardButton("📅 Моё расписание"))
        markup.row(types.KeyboardButton("👥 Все группы"), types.KeyboardButton("🔍 Выбрать группу"))
        markup.row(types.KeyboardButton("ℹ️ Помощь"))
        
        bot.send_message(message.chat.id, 
                        f"✅ <b>Группа {group_number} сохранена!</b>\n\n"
                        f"Теперь вы можете просматривать расписание через меню ниже:",
                        parse_mode='HTML',
                        reply_markup=markup)
        
    except Exception as e:
        error_message = f"❌ <b>ОШИБКА ПРИ СОХРАНЕНИИ ГРУППЫ:</b>\n<code>{str(e)}</code>"
        bot.send_message(message.chat.id, error_message, parse_mode='HTML')

def process_group_selection(message):
    try:
        if not message.text:
            bot.send_message(message.chat.id, "❌ Не получен текст сообщения")
            return
            
        group_number = message.text.strip()
        
        if group_number == "⬅️ Назад":
            main_menu(message)
            return
        
        user_data = user_manager.get_user_data(message.chat.id)
        if not user_data:
            bot.send_message(message.chat.id, "❌ Сначала загрузите файл с расписанием!")
            return
        
        available_groups = user_data.available_groups
        if group_number not in available_groups:
            bot.send_message(message.chat.id, 
                           f"❌ Группа {group_number} не найдена. Доступные группы: {', '.join(available_groups)}")
            return
        
        user_data.settings.user_group = group_number
        user_manager.set_user_data(message.chat.id, user_data)
        
        schedule = Schedule(user_data.schedule_data)
        group_exams = schedule.get_exams_by_group(group_number)
        
        response = f"📅 <b>Расписание для группы {group_number}:</b>\n\n"
        
        for exam in group_exams:
            response += f"<b>{exam.subject}</b>\n"
            response += f"📅 {exam.date}"
            if exam.time:
                response += f" в {exam.time}"
            if exam.cabinet:
                response += f"\n🏫 Каб. {exam.cabinet}"
            if exam.teacher:
                response += f"\n👨‍🏫 {exam.teacher}"
            response += "\n" + "─" * 30 + "\n\n"
        
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.row(types.KeyboardButton("👥 Выбрать другую группу"))
        markup.row(types.KeyboardButton("📅 Моё расписание"), types.KeyboardButton("👥 Все группы"))
        markup.row(types.KeyboardButton("⬅️ Главное меню"))
        
        bot.send_message(message.chat.id, response, parse_mode='HTML', reply_markup=markup)
        
    except Exception as e:
        error_message = f"❌ <b>ОШИБКА:</b>\n<code>{str(e)}</code>"
        bot.send_message(message.chat.id, error_message, parse_mode='HTML')

def save_user_data(chat_id, exams, file_name):
    user_data = UserData(
        schedule_data=exams,
        file_name=file_name,
        available_groups=list(set(exam.group for exam in exams))
    )
    user_manager.set_user_data(chat_id, user_data)

def main_menu(message):
    user_data = user_manager.get_user_data(message.chat.id)
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    
    if user_data and user_data.settings.user_group:
        markup.row(types.KeyboardButton("📅 Моё расписание"))
        markup.row(types.KeyboardButton("👥 Все группы"), types.KeyboardButton("🔍 Выбрать группу"))
        markup.row(types.KeyboardButton("🔔 Напоминания"), types.KeyboardButton("📅 Завтра"))  # ⬅️ НОВЫЕ КНОПКИ
        markup.row(types.KeyboardButton("ℹ️ Помощь"))
    else:
        markup.row(types.KeyboardButton("📁 Загрузить файл"))
        markup.row(types.KeyboardButton("ℹ️ Помощь"))
    
    bot.send_message(message.chat.id,
                   "🤖 <b>Главное меню</b>\n\n"
                   "Выберите действие:",
                   parse_mode='HTML',
                   reply_markup=markup)

@bot.message_handler(func=lambda message: message.text and message.text == "⬅️ Назад")
def back_handler(message):
    main_menu(message)

@bot.message_handler(func=lambda message: message.text and message.text == "📅 Моё расписание")
def my_schedule_button_handler(message):
    my_schedule_handler(message)

@bot.message_handler(func=lambda message: message.text and message.text == "👥 Все группы")
def all_groups_button_handler(message):
    all_groups_handler(message)

@bot.message_handler(func=lambda message: message.text and message.text in ["🔍 Выбрать группу", "👥 Выбрать другую группу"])
def choose_group_button_handler(message):
    groups_handler(message)

@bot.message_handler(func=lambda message: message.text and message.text == "📅 Экзамены на неделю")
def weekly_exams_handler(message):
    try:
        user_data = user_manager.get_user_data(message.chat.id)
        if not user_data or not user_data.settings.user_group:
            bot.send_message(message.chat.id, "❌ Сначала загрузите файл и укажите группу!")
            return
        
        upcoming_exams = get_upcoming_exams(message.chat.id, 7)
        
        if not upcoming_exams:
            bot.send_message(message.chat.id, "🎉 На этой неделе экзаменов нет! Можно спокойно готовиться 😊")
            return
        
        message_text = "🔔 <b>Экзамены на неделю:</b>\n\n"
        
        for exam in upcoming_exams:
            days_text = get_days_text(exam.days_until)
            message_text += f"📚 <b>{exam.subject}</b>\n"
            message_text += f"📅 {exam.date} ({days_text})\n"
            if exam.time:
                message_text += f"⏰ {exam.time}\n"
            if exam.cabinet:
                message_text += f"🏫 Каб. {exam.cabinet}\n"
            if exam.teacher:
                message_text += f"👨‍🏫 {exam.teacher}\n"
            message_text += "─" * 30 + "\n\n"
        
        message_text += "\nУдачи в подготовке! 🎯"
        
        bot.send_message(message.chat.id, message_text, parse_mode='HTML')
        
    except Exception as e:
        bot.send_message(message.chat.id, "❌ Произошла ошибка при получении расписания")
        print(f"Ошибка в weekly_exams_handler: {e}")

@bot.message_handler(commands=['week'])
def week_exams_command_handler(message):
    weekly_exams_handler(message)

@bot.message_handler(commands=['reminders'])
def reminders_handler(message):
    user_data = user_manager.get_user_data(message.chat.id)
    if not user_data:
        bot.send_message(message.chat.id, "❌ Сначала загрузите файл с расписанием!")
        return
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    
    if user_data.settings.reminders_enabled:
        markup.row(types.KeyboardButton("🔕 Выключить напоминания"))
        status = "✅ ВКЛЮЧЕНЫ"
    else:
        markup.row(types.KeyboardButton("🔔 Включить напоминания"))
        status = "❌ ВЫКЛЮЧЕНЫ"
    
    markup.row(types.KeyboardButton("📅 Завтрашние экзамены"))
    markup.row(types.KeyboardButton("📅 Экзамены на неделю"))
    markup.row(types.KeyboardButton("⬅️ Главное меню"))
    
    bot.send_message(message.chat.id,
                   f"🔔 <b>Управление напоминаниями</b>\n\n"
                   f"Статус: {status}\n\n"
                   f"<b>Что включено:</b>\n"
                   f"• Ежедневные напоминания (18:00)\n"
                   f"• Еженедельные обзоры (понедельник 10:00)\n\n"
                   f"Выберите действие:",
                   parse_mode='HTML',
                   reply_markup=markup)

@bot.message_handler(commands=['tomorrow'])
def tomorrow_exams_handler(message):
    user_data = user_manager.get_user_data(message.chat.id)
    if not user_data or not user_data.settings.user_group:
        bot.send_message(message.chat.id, "❌ Сначала загрузите файл и укажите группу!")
        return
    
    tomorrow_exams = get_upcoming_exams(message.chat.id, 1)
    
    if not tomorrow_exams:
        bot.send_message(message.chat.id, "🎉 На завтра экзаменов нет! Можно отдохнуть 😊")
        return
    
    message_text = "🔔 <b>Экзамены на завтра:</b>\n\n"
    
    for exam in tomorrow_exams:
        message_text += f"📚 <b>{exam.subject}</b>\n"
        message_text += f"📅 {exam.date} (ЗАВТРА)\n"
        if exam.time:
            message_text += f"⏰ {exam.time}\n"
        if exam.cabinet:
            message_text += f"🏫 Каб. {exam.cabinet}\n"
        if exam.teacher:
            message_text += f"👨‍🏫 {exam.teacher}\n"
        message_text += "─" * 30 + "\n\n"
    
    bot.send_message(message.chat.id, message_text, parse_mode='HTML')

@bot.message_handler(func=lambda message: message.text in ["🔔 Включить напоминания", "🔕 Выключить напоминания"])
def toggle_reminders_handler(message):
    user_data = user_manager.get_user_data(message.chat.id)
    if not user_data:
        bot.send_message(message.chat.id, "❌ Сначала загрузите файл с расписанием!")
        return
    
    if message.text == "🔔 Включить напоминания":
        user_data.settings.reminders_enabled = True
        response = "✅ Напоминания включены!\n\nВы будете получать:\n• Ежедневные уведомления о завтрашних экзаменах\n• Еженедельные обзоры"
    else:
        user_data.settings.reminders_enabled = False
        response = "🔕 Напоминания выключены"
    
    user_manager.set_user_data(message.chat.id, user_data)
    bot.send_message(message.chat.id, response)

@bot.message_handler(func=lambda message: message.text == "📅 Завтрашние экзамены")
def tomorrow_button_handler(message):
    tomorrow_exams_handler(message)

@bot.message_handler(func=lambda message: message.text and message.text == "📁 Загрузить файл")
def upload_file_button_handler(message):
    bot.send_message(message.chat.id, "📎 Пришлите файл с расписанием (Excel или Word)")

@bot.message_handler(func=lambda message: message.text and message.text == "⬅️ Главное меню")
def main_menu_button_handler(message):
    main_menu(message)

@bot.message_handler(func=lambda message: message.text and message.text == "ℹ️ Помощь")
def help_button_handler(message):
    help_handler(message)
    
    

# Главный обработчик текстовых сообщений
@bot.message_handler(func=lambda message: True)
def text_message_handler(message):
    try:
        # Проверяем что message.text существует
        if not message.text:
            bot.send_message(message.chat.id, "❌ Не получен текст сообщения")
            return
            
        user_data = user_manager.get_user_data(message.chat.id)
        
        # Если пользователь выбирает группу из доступных
        if user_data and user_data.available_groups and message.text in user_data.available_groups:
            process_group_selection(message)
        # Если пользователь вводит номер группы вручную
        elif user_data and user_data.available_groups and message.text.isdigit():
            process_group_selection(message)
        else:
            # Показываем главное меню для неизвестных команд
            main_menu(message)
            
    except Exception as e:
        error_message = f"❌ <b>ОШИБКА ОБРАБОТКИ СООБЩЕНИЯ:</b>\n<code>{str(e)}</code>"
        bot.send_message(message.chat.id, error_message, parse_mode='HTML')
        main_menu(message)
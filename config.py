import os

BOT_TOKEN = os.getenv('BOT_TOKEN', 'Вставьте ваш токен')

MAX_FILE_SIZE = 10 * 1024 * 1024
SUPPORTED_EXTENSIONS = ['.xlsx', '.xls', '.docx', '.doc']

REMINDER_TIME = "10:00" 
DAILY_REMINDER_TIME = "09:00"

DATE_FORMATS = ['%d.%m.%Y', '%d/%m/%Y', '%d-%m-%Y']
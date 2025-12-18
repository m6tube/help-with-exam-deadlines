import threading
import time
import schedule
from datetime import datetime, timedelta
from models.user_data import UserDataManager
from models.schedule import Schedule
from utils.helpers import format_exams_message, get_days_text

user_manager = UserDataManager()

def get_upcoming_exams(user_id, days_ahead=7):
    """Получает экзамены на ближайшие days_ahead дней"""
    user_data = user_manager.get_user_data(user_id)
    if not user_data or not user_data.settings.user_group:
        return []
    
    schedule_obj = Schedule(user_data.schedule_data)
    return schedule_obj.get_upcoming_exams(user_data.settings.user_group, days_ahead)

def send_daily_reminders():
    """Ежедневные напоминания о завтрашних экзаменах"""
    from bot.handlers import bot
    
    try:
        for user_id in user_manager.get_all_users():
            user_data = user_manager.get_user_data(user_id)
            if user_data and user_data.settings.reminders_enabled:
                # Экзамены на завтра
                tomorrow_exams = get_upcoming_exams(user_id, 1)
                
                if tomorrow_exams:
                    message = "🔔 <b>Напоминание о завтрашних экзаменах:</b>\n\n"
                    
                    for exam in tomorrow_exams:
                        message += f"📚 <b>{exam.subject}</b>\n"
                        message += f"   📅 {exam.date} (ЗАВТРА)\n"
                        if exam.time:
                            message += f"   ⏰ {exam.time}\n"
                        if exam.cabinet:
                            message += f"   🏫 Каб. {exam.cabinet}\n"
                        if exam.teacher:
                            message += f"   👨‍🏫 {exam.teacher}\n"
                        message += "─" * 30 + "\n"
                    
                    message += "\nУдачи в подготовке! 🎯"
                    
                    try:
                        bot.send_message(user_id, message, parse_mode='HTML')
                    except Exception as e:
                        if "bot was blocked" in str(e).lower():
                            user_manager.delete_user_data(user_id)
        
    except Exception as e:
        print(f"❌ Ошибка при отправке ежедневных напоминаний: {e}")

def send_weekly_reminders():
    """Еженедельные напоминания о предстоящих экзаменах"""
    from bot.handlers import bot
    
    try:
        for user_id in user_manager.get_all_users():
            user_data = user_manager.get_user_data(user_id)
            if user_data and user_data.settings.reminders_enabled:
                # Экзамены на ближайшую неделю
                weekly_exams = get_upcoming_exams(user_id, 7)
                
                if weekly_exams:
                    message = "📅 <b>Еженедельное напоминание о предстоящих экзаменах:</b>\n\n"
                    
                    for exam in weekly_exams:
                        days_text = get_days_text(exam.days_until)
                        message += f"📚 <b>{exam.subject}</b>\n"
                        message += f"   📅 {exam.date} ({days_text})\n"
                        if exam.time:
                            message += f"   ⏰ {exam.time}\n"
                        if exam.cabinet:
                            message += f"   🏫 Каб. {exam.cabinet}\n"
                        message += "─" * 30 + "\n"
                    
                    message += "\nНе откладывайте подготовку! 📖"
                    
                    try:
                        bot.send_message(user_id, message, parse_mode='HTML')
                    except Exception as e:
                        if "bot was blocked" in str(e).lower():
                            user_manager.delete_user_data(user_id)
        
    except Exception as e:
        print(f"❌ Ошибка при отправке еженедельных напоминаний: {e}")

def reminder_scheduler():
    """Запускает планировщик напоминаний"""
    # Ежедневные напоминания в 18:00
    schedule.every().day.at("18:00").do(send_daily_reminders)
    
    # Еженедельные напоминания в понедельник в 10:00
    schedule.every().monday.at("10:00").do(send_weekly_reminders)
    
    print("✅ Планировщик напоминаний запущен")
    
    while True:
        schedule.run_pending()
        time.sleep(60)
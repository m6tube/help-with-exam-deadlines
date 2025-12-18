from datetime import datetime
from typing import List
from models.schedule import Exam

def format_exams_message(exams: List[Exam], title: str = "Расписание экзаменов") -> str:
    """Форматирует список экзаменов в сообщение"""
    if not exams:
        return f"❌ {title} не найдено"
    
    response = f"📅 <b>{title}:</b>\n\n"
    
    for i, exam in enumerate(exams, 1):
        response += f"<b>Экзамен {i}:</b>\n"
        response += f"• <b>Предмет:</b> {exam.subject}\n"
        if exam.date:
            response += f"• <b>Дата:</b> {exam.date}\n"
        if exam.time:
            response += f"• <b>Время:</b> {exam.time}\n"
        if exam.cabinet:
            response += f"• <b>Кабинет:</b> {exam.cabinet}\n"
        if exam.teacher:
            response += f"• <b>Преподаватель:</b> {exam.teacher}\n"
        response += "─" * 30 + "\n\n"
    
    return response

def split_long_message(message: str, max_length: int = 4000) -> List[str]:
    """Разбивает длинное сообщение на части"""
    if len(message) <= max_length:
        return [message]
    
    parts = []
    while len(message) > max_length:
        split_pos = message.rfind('\n', 0, max_length)
        if split_pos == -1:
            split_pos = max_length
        parts.append(message[:split_pos])
        message = message[split_pos:].lstrip()
    
    if message:
        parts.append(message)
    
    return parts

def get_days_text(days: int) -> str:
    """Возвращает текст для количества дней"""
    if days == 0:
        return "СЕГОДНЯ"
    elif days == 1:
        return "ЗАВТРА"
    else:
        return f"через {days} дней"
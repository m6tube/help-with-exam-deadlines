import re
from typing import List
from models.schedule import Exam

class BaseParser:
    def parse_table_structure(self, text: str) -> List[Exam]:
        """Парсер для формата с разделителем |"""
        print(f"🔧 Парсинг текста: {len(text)} символов")
        
        exams = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or len(line) < 10:
                continue
            
            # Ищем строки в формате: группа | предмет | дата время | кабинет | преподаватель
            if '|' in line:
                exam_data = self._parse_pipe_format(line)
                if exam_data and exam_data['subject']:
                    exams.append(Exam(**exam_data))
                    print(f"✅ Найден: {exam_data}")
        
        print(f"🎯 Найдено экзаменов: {len(exams)}")
        return exams

    def _parse_pipe_format(self, line: str) -> dict:
        """Парсит строку в формате с разделителем |"""
        parts = [part.strip() for part in line.split('|')]
        
        if len(parts) < 3:
            return None
        
        # Группа (первая часть)
        group_match = re.search(r'(\d{1,3}[А-ЯA-Z]?)', parts[0])
        if not group_match:
            return None
        
        group = group_match.group(1)
        
        # Предмет (вторая часть)
        subject = parts[1].strip()
        if not subject or len(subject) < 2:
            return None
        
        # Дата и время (третья часть)
        date_match = re.search(r'(\d{2}\.\d{2}\.\d{4})', parts[2])
        if not date_match:
            return None
        
        date = date_match.group(1)
        
        # Время
        time_match = re.search(r'в\s*(\d{1,2}[\.:]\d{2})', parts[2])
        time = time_match.group(1).replace('.', ':') if time_match else ""
        
        # Кабинет (четвертая часть, если есть)
        cabinet = ""
        if len(parts) > 3:
            cabinet_match = re.search(r'каб\.?\s*№?\s*(\d+)', parts[3].lower())
            cabinet = cabinet_match.group(1) if cabinet_match else ""
        
        # Преподаватель (пятая часть, если есть)
        teacher = ""
        if len(parts) > 4:
            teacher_match = re.search(r'([А-Я][а-я]+\s+[А-Я]\.[А-Я]?\.)', parts[4])
            teacher = teacher_match.group(1) if teacher_match else parts[4].strip()
        
        return {
            'group': group,
            'subject': subject,
            'date': date,
            'time': time,
            'cabinet': cabinet,
            'teacher': teacher
        }
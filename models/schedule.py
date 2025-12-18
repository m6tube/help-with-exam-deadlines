from datetime import datetime
from dataclasses import dataclass
from typing import List

@dataclass
class Exam:
    subject: str
    date: str
    time: str
    cabinet: str
    teacher: str
    group: str
    days_until: int = 0

    def get_formatted_date(self) -> str:
        try:
            exam_date = datetime.strptime(self.date, '%d.%m.%Y')
            return exam_date.strftime('%d.%m.%Y')
        except:
            return self.date

    def get_days_until_exam(self) -> int:
        try:
            exam_date = datetime.strptime(self.date, '%d.%m.%Y')
            today = datetime.now()
            return (exam_date - today).days
        except:
            return 999

class Schedule:
    def __init__(self, exams: List[Exam] = None):
        self.exams = exams or []

    def get_exams_by_group(self, group: str) -> List[Exam]:
        return [exam for exam in self.exams if exam.group == group]

    def get_upcoming_exams(self, group: str, days_ahead: int = 7) -> List[Exam]:
        group_exams = self.get_exams_by_group(group)
        upcoming = []
        
        for exam in group_exams:
            days_until = exam.get_days_until_exam()
            if 0 <= days_until <= days_ahead:
                exam.days_until = days_until
                upcoming.append(exam)
        
        # Сортируем по дате
        upcoming.sort(key=lambda x: x.get_days_until_exam())
        return upcoming

    def get_available_groups(self) -> List[str]:
        groups = list(set(exam.group for exam in self.exams))
        groups.sort(key=int)
        return groups
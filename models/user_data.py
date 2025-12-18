from datetime import datetime
from dataclasses import dataclass, field
from typing import Dict, List, Optional

@dataclass
class ScheduleItem:
    group: str
    subject: str
    date: str
    time: str = ""
    cabinet: str = ""
    teacher: str = ""

@dataclass
class UserSettings:
    user_group: str = ""
    reminders_enabled: bool = True 
    daily_reminders: bool = True
    loaded_at: datetime = field(default_factory=datetime.now)

@dataclass
class UserData:
    schedule_data: List[ScheduleItem] = field(default_factory=list)
    settings: UserSettings = field(default_factory=UserSettings)
    file_name: str = ""
    available_groups: List[str] = field(default_factory=list)

class UserDataManager:
    def __init__(self):
        self._user_data: Dict[int, UserData] = {}
        self._reminder_settings: Dict[int, Dict] = {}

    def get_user_data(self, user_id: int) -> Optional[UserData]:
        return self._user_data.get(user_id)

    def set_user_data(self, user_id: int, user_data: UserData):
        self._user_data[user_id] = user_data

    def delete_user_data(self, user_id: int):
        if user_id in self._user_data:
            del self._user_data[user_id]

    def get_reminder_settings(self, user_id: int) -> Dict:
        return self._reminder_settings.get(user_id, {})

    def set_reminder_settings(self, user_id: int, settings: Dict):
        self._reminder_settings[user_id] = settings

    def get_all_users(self) -> List[int]:
        return list(self._user_data.keys())
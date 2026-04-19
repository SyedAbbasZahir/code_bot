from abc import ABC, abstractmethod
from typing import List, Dict, Optional

class BaseDatabaseAdapter(ABC):
    @abstractmethod
    def connect(self): pass

    @abstractmethod
    def init_schema(self): pass

    @abstractmethod
    def create_user(self, username: str, email: str, password_hash: str) -> str: pass

    @abstractmethod
    def get_user(self, username: str) -> Optional[Dict]: pass

    @abstractmethod
    def save_chat(self, user_id: str, mode: str, user_msg: str, ai_res: str) -> str: pass

    @abstractmethod
    def get_chats(self, user_id: str, mode: Optional[str]=None, keyword: Optional[str]=None, date_from: Optional[str]=None) -> List[Dict]: pass

    @abstractmethod
    def delete_chat(self, user_id: str, chat_id: str) -> bool: pass

    @abstractmethod
    def get_settings(self, user_id: str) -> Dict: pass

    @abstractmethod
    def update_settings(self, user_id: str, db_pref: str, theme: str, api_key: str): pass
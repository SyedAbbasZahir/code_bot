from database.factory import get_db_adapter

class ChatManager:
    def __init__(self):
        self.db = get_db_adapter()
        self.db.connect()
        self.db.init_schema()

    def save(self, user_id, mode, msg, response):
        return self.db.save_chat(user_id, mode, msg, response)

    def fetch(self, user_id, mode=None, keyword="", date_from=""):
        return self.db.get_chats(user_id, mode=mode if mode != "all" else None,
                                 keyword=keyword if keyword else None,
                                 date_from=date_from if date_from else None)

    def delete(self, user_id, chat_id):
        return self.db.delete_chat(user_id, chat_id)

    def get_settings(self, user_id):
        return self.db.get_settings(user_id)

    def update_settings(self, user_id, db_pref, theme, api_key):
        self.db.update_settings(user_id, db_pref, theme, api_key)
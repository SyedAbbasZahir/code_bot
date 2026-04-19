import pymongo, uuid
from datetime import datetime
from typing import Optional, Dict, List
from .base import BaseDatabaseAdapter
from config import MONGO_URI

class MongoDBAdapter(BaseDatabaseAdapter):
    def __init__(self):
        self.client = pymongo.MongoClient(MONGO_URI)
        self.db = self.client["ai_code_bot"]

    def connect(self): return self.client

    def init_schema(self):
        self.db.create_collection("users", check_exists=False)
        self.db.users.create_index("username", unique=True)
        self.db.create_collection("chats", check_exists=False)
        self.db.chats.create_index("user_id")
        self.db.create_collection("settings", check_exists=False)
        self.db.settings.create_index("user_id", unique=True)

    def create_user(self, username, email, password_hash):
        uid = str(uuid.uuid4())
        self.db.users.insert_one({"id": uid, "username": username, "email": email, "password_hash": password_hash, "created_at": datetime.utcnow()})
        return uid

    def get_user(self, username):
        return self.db.users.find_one({"username": username})

    def save_chat(self, user_id, mode, user_msg, ai_res):
        cid = str(uuid.uuid4())
        self.db.chats.insert_one({"id": cid, "user_id": user_id, "mode": mode, "user_message": user_msg, "ai_response": ai_res, "timestamp": datetime.utcnow()})
        return cid

    def get_chats(self, user_id, mode=None, keyword=None, date_from=None):
        q = {"user_id": user_id}
        if mode: q["mode"] = mode
        if keyword: q["$or"] = [{"user_message": {"$regex": keyword, "$options": "i"}}, {"ai_response": {"$regex": keyword, "$options": "i"}}]
        if date_from: q["timestamp"] = {"$gte": date_from}
        cursor = self.db.chats.find(q).sort("timestamp", -1)
        return list(cursor)

    def delete_chat(self, user_id, chat_id):
        res = self.db.chats.delete_one({"user_id": user_id, "id": chat_id})
        return res.deleted_count > 0

    def get_settings(self, user_id):
        res = self.db.settings.find_one({"user_id": user_id})
        return res or {"user_id": user_id, "preferred_db": "mongo", "theme": "light", "api_key": ""}

    def update_settings(self, user_id, db_pref, theme, api_key):
        self.db.settings.update_one({"user_id": user_id}, {"$set": {"preferred_db": db_pref, "theme": theme, "api_key": api_key}}, upsert=True)
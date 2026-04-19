import sqlite3, os, json, uuid
from typing import Optional, Dict, List
from .base import BaseDatabaseAdapter

class SQLiteAdapter(BaseDatabaseAdapter):
    def __init__(self, db_path="codebot.db"):
        self.db_path = db_path

    def connect(self):
        return sqlite3.connect(self.db_path, check_same_thread=False)

    def init_schema(self):
        with self.connect() as conn:
            c = conn.cursor()
            c.executescript("""
                CREATE TABLE IF NOT EXISTS users (id TEXT PRIMARY KEY, username TEXT UNIQUE, email TEXT UNIQUE, password_hash TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
                CREATE TABLE IF NOT EXISTS chats (id TEXT PRIMARY KEY, user_id TEXT, mode TEXT, user_message TEXT, ai_response TEXT, timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
                CREATE TABLE IF NOT EXISTS settings (user_id TEXT PRIMARY KEY, preferred_db TEXT, theme TEXT, api_key TEXT);
            """)

    def create_user(self, username, email, password_hash):
        uid = str(uuid.uuid4())
        with self.connect() as conn:
            conn.execute("INSERT INTO users (id, username, email, password_hash) VALUES (?, ?, ?, ?)", 
             (uid, username, email, password_hash))
        return uid

    def get_user(self, username):
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
            return dict(zip(["id","username","email","password_hash","created_at"], row)) if row else None

    def save_chat(self, user_id, mode, user_msg, ai_res):
        cid = str(uuid.uuid4())
        with self.connect() as conn:
            conn.execute("INSERT INTO chats (id, user_id, mode, user_message, ai_response) VALUES (?, ?, ?, ?, ?)", (cid, user_id, mode, user_msg, ai_res))
        return cid

    def get_chats(self, user_id, mode=None, keyword=None, date_from=None):
        with self.connect() as conn:
            sql = "SELECT id, mode, user_message, ai_response, timestamp FROM chats WHERE user_id=?"
            params = [user_id]
            if mode:
                sql += " AND mode=?"
                params.append(mode)
            if keyword:
                sql += " AND (user_message LIKE ? OR ai_response LIKE ?)"
                params.extend([f"%{keyword}%", f"%{keyword}%"])
            if date_from:
                sql += " AND timestamp >= ?"
                params.append(date_from)
            sql += " ORDER BY timestamp DESC"
            rows = conn.execute(sql, params).fetchall()
            return [dict(zip(["id","mode","user_message","ai_response","timestamp"], r)) for r in rows]

    def delete_chat(self, user_id, chat_id):
        with self.connect() as conn:
            res = conn.execute("DELETE FROM chats WHERE user_id=? AND id=?", (user_id, chat_id))
        return res.rowcount > 0

    def get_settings(self, user_id):
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM settings WHERE user_id=?", (user_id,)).fetchone()
            return dict(zip(["user_id","db_pref","theme","api_key"], row)) if row else {"user_id": user_id, "db_pref": "sqlite", "theme": "light", "api_key": ""}

    def update_settings(self, user_id, db_pref, theme, api_key):
        with self.connect() as conn:
            conn.execute("INSERT INTO settings VALUES (?, ?, ?, ?) ON CONFLICT(user_id) DO UPDATE SET preferred_db=?, theme=?, api_key=?",
                         (user_id, db_pref, theme, api_key, db_pref, theme, api_key))
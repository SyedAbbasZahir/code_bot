import mysql.connector, uuid
from typing import Optional, Dict, List
from .base import BaseDatabaseAdapter
from config import MYSQL_CONFIG

class MySQLAdapter(BaseDatabaseAdapter):
    def __init__(self):
        self.config = MYSQL_CONFIG.copy()
        self.config["raise_on_warnings"] = True

    def connect(self):
        return mysql.connector.connect(**self.config)

    def init_schema(self):
        with self.connect() as conn:
            c = conn.cursor()
            c.execute("""CREATE TABLE IF NOT EXISTS users (id VARCHAR(36) PRIMARY KEY, username VARCHAR(50) UNIQUE, email VARCHAR(100) UNIQUE, password_hash VARCHAR(256), created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
            c.execute("""CREATE TABLE IF NOT EXISTS chats (id VARCHAR(36) PRIMARY KEY, user_id VARCHAR(36), mode VARCHAR(20), user_message TEXT, ai_response TEXT, timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP, INDEX idx_user (user_id))""")
            c.execute("""CREATE TABLE IF NOT EXISTS settings (user_id VARCHAR(36) PRIMARY KEY, preferred_db VARCHAR(20), theme VARCHAR(20), api_key VARCHAR(256))""")
            conn.commit()

    def create_user(self, username, email, password_hash):
        uid = str(uuid.uuid4())
        with self.connect() as conn:
            c = conn.cursor()
            c.execute("INSERT INTO users (id, username, email, password_hash) VALUES (%s, %s, %s, %s)", (uid, username, email, password_hash))
            conn.commit()
        return uid

    def get_user(self, username):
        with self.connect() as conn:
            c = conn.cursor(dictionary=True)
            c.execute("SELECT * FROM users WHERE username=%s", (username,))
            return c.fetchone()

    def save_chat(self, user_id, mode, user_msg, ai_res):
        cid = str(uuid.uuid4())
        with self.connect() as conn:
            c = conn.cursor()
            c.execute("INSERT INTO chats (id, user_id, mode, user_message, ai_response) VALUES (%s,%s,%s,%s,%s)", (cid, user_id, mode, user_msg, ai_res))
            conn.commit()
        return cid

    def get_chats(self, user_id, mode=None, keyword=None, date_from=None):
        with self.connect() as conn:
            c = conn.cursor(dictionary=True)
            sql = "SELECT id, mode, user_message, ai_response, timestamp FROM chats WHERE user_id=%s"
            params = [user_id]
            if mode: sql += " AND mode=%s"; params.append(mode)
            if keyword: sql += " AND (user_message LIKE %s OR ai_response LIKE %s)"; params.extend([f"%{keyword}%", f"%{keyword}%"])
            if date_from: sql += " AND timestamp >= %s"; params.append(date_from)
            sql += " ORDER BY timestamp DESC"
            c.execute(sql, params)
            return c.fetchall()

    def delete_chat(self, user_id, chat_id):
        with self.connect() as conn:
            c = conn.cursor()
            c.execute("DELETE FROM chats WHERE user_id=%s AND id=%s", (user_id, chat_id))
            conn.commit()
            return c.rowcount > 0

    def get_settings(self, user_id):
        with self.connect() as conn:
            c = conn.cursor(dictionary=True)
            c.execute("SELECT * FROM settings WHERE user_id=%s", (user_id,))
            res = c.fetchone()
            return res or {"user_id": user_id, "db_pref": "mysql", "theme": "light", "api_key": ""}

    def update_settings(self, user_id, db_pref, theme, api_key):
        with self.connect() as conn:
            c = conn.cursor()
            c.execute("INSERT INTO settings VALUES (%s,%s,%s,%s) ON DUPLICATE KEY UPDATE preferred_db=%s, theme=%s, api_key=%s",
                         (user_id, db_pref, theme, api_key, db_pref, theme, api_key))
            conn.commit()
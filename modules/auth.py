import hashlib, os, uuid
from config import DB_TYPE
from database.factory import get_db_adapter

def hash_password(password: str) -> tuple:
    salt = os.urandom(16)
    pw_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)
    return salt.hex() + ":" + pw_hash.hex()

def verify_password(stored: str, password: str) -> bool:
    try:
        salt_hex, pw_hex = stored.split(":")
        salt = bytes.fromhex(salt_hex)
        pw_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000).hex()
        return pw_hex == pw_hash
    except: return False

class AuthManager:
    def __init__(self):
        self.db = get_db_adapter()
        self.db.connect()
        self.db.init_schema()

    def register(self, username, email, password):
        if self.db.get_user(username): return False, "Username exists"
        uid = self.db.create_user(username, email, hash_password(password))
        self.db.update_settings(uid, DB_TYPE, "light", "")
        return True, uid

    def login(self, username, password):
        user = self.db.get_user(username)
        if not user or not verify_password(user.get("password_hash", ""), password):
            return False, None, "Invalid credentials"
        return True, user, "Success"

    def ensure_guest(self):
        user = self.db.get_user("__guest__")
        if not user:
            uid = self.db.create_user("__guest__", "guest@ai.com", hash_password("guest"))
            self.db.update_settings(uid, DB_TYPE, "light", "")
            return {"id": uid, "username": "Guest"}
        return user
import os
from dotenv import load_dotenv
load_dotenv()

DB_TYPE = os.getenv("DB_TYPE", "sqlite")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
MODEL_NAME = "gpt-3.5-turbo"

MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", ""),
    "database": os.getenv("MYSQL_DATABASE", "ai_code_bot")
}
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
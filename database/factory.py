from config import DB_TYPE
from .sqlite_db import SQLiteAdapter
from .mysql_db import MySQLAdapter
from .mongo_db import MongoDBAdapter

def get_db_adapter():
    db = DB_TYPE.lower()
    if db == "sqlite": return SQLiteAdapter()
    elif db == "mysql": return MySQLAdapter()
    elif db == "mongo": return MongoDBAdapter()
    raise ValueError(f"Unsupported DB_TYPE: {db}")
import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": "localhost",
    "database": "unimate_db",
    "user": "postgres",
    "password": os.getenv("DB_PASSWORD", "postgres")
}
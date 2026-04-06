"""
NUTRIPLAN - Configuración central
"""
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:password@localhost/nutriplan_db")
SECRET_KEY = "nutriplan2025"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 480

ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:5173",
]

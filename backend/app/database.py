import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")
URL = os.getenv("DATABASE_URL", "sqlite:///./indian_food_ai.db")
if URL.startswith("sqlite"):
    URL = f"sqlite:///{(ROOT / 'backend' / 'indian_food_ai.db').as_posix()}"
    ARGS = {"check_same_thread": False}
else:
    ARGS = {}
engine = create_engine(URL, connect_args=ARGS, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

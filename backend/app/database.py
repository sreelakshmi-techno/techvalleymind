from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# 🔐 Use ENV variable (BEST PRACTICE)
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:technovalley@localhost:5432/ai_chat"
)

# 🚀 Create Engine
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True  # avoids connection drop issues
)

# 🧩 Session Factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# 📦 Base Model
Base = declarative_base()

# 🔄 Dependency (used in routes)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

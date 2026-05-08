from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from app.database import Base


class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    phone = Column(String(30))
    course = Column(String(100))
    mode = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)
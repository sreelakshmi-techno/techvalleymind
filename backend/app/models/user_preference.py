from sqlalchemy import Column, Integer, String
from app.database import Base

class UserPreference(Base):
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True)

    preferred_course = Column(String, nullable=True)
    interest = Column(String, nullable=True)
    mode = Column(String, nullable=True)
from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime

from app.database import Base


class Action(Base):
    __tablename__ = "actions"

    id = Column(Integer, primary_key=True, index=True)

    action_type = Column(String, nullable=False)

    description = Column(Text, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)
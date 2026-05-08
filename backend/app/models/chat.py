from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from app.database import Base


class ChatLog(Base):
    __tablename__ = "chat_logs"

    id = Column(Integer, primary_key=True, index=True)

    # 🔗 Session tracking (important for conversations)
    session_id = Column(String, index=True)

    # 💬 Chat content
    user_message = Column(Text)
    ai_response = Column(Text)

    # ⏱️ Timestamp (VERY IMPORTANT)
    created_at = Column(DateTime, default=datetime.utcnow)


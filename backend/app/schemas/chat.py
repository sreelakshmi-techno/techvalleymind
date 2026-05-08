from pydantic import BaseModel
from typing import Optional


# 📩 Request Schema
class ChatRequest(BaseModel):
    session_id: str
    message: str

    # 🔥 Future-ready fields (optional)
    user_name: Optional[str] = None
    phone_number: Optional[str] = None


# 📤 Response Schema
class ChatResponse(BaseModel):
    session_id: str
    user_message: str
    ai_response: str

    # Optional metadata
    status: Optional[str] = "success"


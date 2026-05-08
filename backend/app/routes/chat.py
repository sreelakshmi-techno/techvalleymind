from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.ai_service import get_ai_response
from app.models.chat import ChatLog
from app.models.lead import Lead
from app.database import get_db

# ✅ NEW IMPORT (long-term memory)
from app.services.preference_service import save_preference

router = APIRouter(tags=["Chat"])


@router.post("/chat", response_model=ChatResponse)
def chat_endpoint(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    try:
        user_message = request.message.strip()

        if not user_message:
            raise HTTPException(
                status_code=400,
                detail="Message cannot be empty."
            )

        # ======================================
        # ✅ NEW: DETECT & STORE USER PREFERENCES
        # ======================================
        message_lower = user_message.lower()

        # Course detection
        if "ai" in message_lower:
            save_preference(db, request.session_id, course="AI")

        elif "data science" in message_lower:
            save_preference(db, request.session_id, course="Data Science")

        # Interest detection
        if "career" in message_lower or "job" in message_lower:
            save_preference(db, request.session_id, interest="career")

        # Mode detection
        if "online" in message_lower:
            save_preference(db, request.session_id, mode="online")

        elif "offline" in message_lower:
            save_preference(db, request.session_id, mode="offline")

        # ======================================
        # ✅ UPDATED AI CALL (pass db)
        # ======================================
        result = get_ai_response(
            user_message,
            request.session_id,
            db
        )

        # ======================================
        # HANDLE NORMAL REPLY / LEAD REPLY
        # ======================================
        if isinstance(result, dict):
            ai_reply = result["message"]
            lead_data = result.get("lead_data")

            if lead_data:
                # ✅ DUPLICATE CHECK
                existing = db.query(Lead).filter(
                    Lead.phone == lead_data["phone"]
                ).first()

                if existing:
                    return ChatResponse(
                        session_id=request.session_id,
                        user_message=user_message,
                        ai_response="This phone number is already registered. Our team will contact you.",
                        status="success"
                    )

                new_lead = Lead(
                    name=lead_data["name"],
                    phone=lead_data["phone"],
                    course=lead_data["course"],
                    mode=lead_data["mode"]
                )
                db.add(new_lead)

        else:
            ai_reply = result

        # ======================================
        # SAVE CHAT LOG
        # ======================================
        new_chat = ChatLog(
            session_id=request.session_id,
            user_message=user_message,
            ai_response=ai_reply
        )

        db.add(new_chat)
        db.commit()

        return ChatResponse(
            session_id=request.session_id,
            user_message=user_message,
            ai_response=ai_reply,
            status="success"
        )

    except HTTPException:
        raise

    except Exception as e:
        print("CHAT ROUTE ERROR:", e)

        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )
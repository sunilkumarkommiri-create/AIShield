from plan_guard import consume_usage
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database import get_db
from auth import get_current_user
from models import User
from ai_service import generate_ai_response
from security_engine import analyze_text
from security_routes import ScanRequest, scan_content


router = APIRouter(
    prefix="/ai",
    tags=["Secure AI"]
)


class ChatRequest(BaseModel):
    text: str = Field(min_length=1, max_length=20000)
    confirm_send: bool = False


@router.post("/chat")
def secure_chat(
    data: ChatRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    security = scan_content(
        ScanRequest(text=data.text),
        db=db,
        user=user
    )

    if security["final_action"] == "Blocked":

        return {
            "status": "Blocked",
            "message": "Potential prompt injection detected.",
            "sent_to_ai": False,
            "security": security
        }

    safe_text = security["leakshield"]["sanitized_text"]

    if not data.confirm_send:

        return {
            "status": "Review required",
            "sent_to_ai": False,
            "sanitized_prompt": safe_text,
            "security": security
        }

    consume_usage(db, user, "ai")
    stage = "Gemini generation"

    try:

        response = generate_ai_response(safe_text)

        if not response:
            raise RuntimeError("Empty Gemini response")

        print("Gemini response received successfully")

        stage = "Response security scan"

        safe_response = analyze_text(response)["sanitized_text"]

        return {
            "status": "Success",
            "action": security["final_action"],
            "sent_to_ai": True,
            "sanitized_prompt": safe_text,
            "ai_response": safe_response,
            "security": security
        }

    except Exception as e:

        print("Error stage:", stage)
        print("Error type:", type(e).__name__)
        print("Error code:", getattr(e, "code", None))

        raise HTTPException(
            status_code=502,
            detail="Gemini AI service is unavailable."
        )
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database import get_db
from auth import get_current_user
from models import User, SecurityEvent

from security_engine import analyze_text
from prompt_guard import analyze_prompt


router = APIRouter(
    prefix="/security",
    tags=["Security"]
)


class ScanRequest(BaseModel):
    text: str = Field(min_length=1, max_length=20000)


@router.post("/scan")
def scan_content(
    data: ScanRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    leak_result = analyze_text(data.text)
    prompt_result = analyze_prompt(data.text)

    if leak_result["total_detected"] > 0:

        db.add(SecurityEvent(
            user_id=user.id,
            event_type="Sensitive Data Detection",
            severity=leak_result["risk_level"],
            action="Redacted",
            description=(
                f'{leak_result["total_detected"]} '
                'sensitive patterns detected'
            )
        ))

    if prompt_result["blocked"]:

        db.add(SecurityEvent(
            user_id=user.id,
            event_type="Prompt Security Violation",
            severity="High",
            action="Blocked",
            description=", ".join(
                prompt_result["detected_indicators"]
            )
        ))

    db.commit()

    return {
        "leakshield": leak_result,
        "promptguard": prompt_result,
        "final_action": (
            "Blocked"
            if prompt_result["blocked"]
            else leak_result["action"]
        )
    }
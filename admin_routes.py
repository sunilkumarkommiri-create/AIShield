from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from pathlib import Path

from database import get_db
from auth import get_current_user
from models import User, SecurityEvent


router = APIRouter(
    prefix="/admin",
    tags=["Admin Security Dashboard"]
)


def require_admin(
    user: User = Depends(get_current_user)
):

    if user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Administrator access required."
        )

    return user


@router.get("/stats")
def admin_stats(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):

    total_users = db.query(User).count()

    total_events = db.query(SecurityEvent).count()

    blocked_events = db.query(SecurityEvent).filter(
        func.lower(SecurityEvent.action) == "blocked"
    ).count()

    redacted_events = db.query(SecurityEvent).filter(
        func.lower(SecurityEvent.action) == "redacted"
    ).count()

    high_risk_events = db.query(SecurityEvent).filter(
        func.lower(SecurityEvent.severity) == "high"
    ).count()

    premium_users = db.query(User).filter(
        User.plan == "premium"
    ).count()

    return {
        "total_users": total_users,
        "total_security_events": total_events,
        "blocked_events": blocked_events,
        "redacted_events": redacted_events,
        "high_risk_events": high_risk_events,
        "premium_users": premium_users
    }


@router.get("/events")
def admin_events(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):

    events = db.query(SecurityEvent).order_by(
        SecurityEvent.created_at.desc()
    ).limit(100).all()

    return [
        {
            "id": event.id,
            "user_id": event.user_id,
            "event_type": event.event_type,
            "severity": event.severity,
            "action": event.action,
            "created_at": event.created_at
        }
        for event in events
    ]


@router.get("/dashboard")
def admin_dashboard(
    admin: User = Depends(require_admin)
):

    return FileResponse(
        Path(__file__).parent / "templates" / "admin.html"
    )
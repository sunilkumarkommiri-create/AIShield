from datetime import datetime, timezone, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import Session
from sqlalchemy.dialects.sqlite import insert

from database import Base, get_db
from models import User
from auth import get_current_user


router = APIRouter(
    prefix="/plans",
    tags=["Subscription Plans"]
)


class DailyUsage(Base):

    __tablename__ = "daily_usage"

    user_id = Column(Integer, primary_key=True)
    day = Column(String(10), primary_key=True)
    feature = Column(String(30), primary_key=True)
    used = Column(Integer, default=0, nullable=False)


PLAN_LIMITS = {
    "free": {
        "ai": 5,
        "pdf": 3
    },
    "premium": {
        "ai": 100,
        "pdf": 30
    }
}


def get_today():

    india_timezone = timezone(
        timedelta(hours=5, minutes=30)
    )

    return datetime.now(
        india_timezone
    ).date().isoformat()


def get_effective_plan(user):

    if user.plan != "premium":
        return "free"

    expiry = user.plan_expires_at

    if not expiry:
        return "free"

    if expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)

    if expiry <= datetime.now(timezone.utc):
        return "free"

    return "premium"


def consume_usage(db, user, feature):

    plan = get_effective_plan(user)

    limit = PLAN_LIMITS[plan][feature]

    statement = insert(DailyUsage).values(
        user_id=user.id,
        day=get_today(),
        feature=feature,
        used=1
    )

    statement = statement.on_conflict_do_update(
        index_elements=["user_id", "day", "feature"],
        set_={
            "used": DailyUsage.used + 1
        },
        where=DailyUsage.used < limit
    )

    result = db.execute(statement)

    if result.rowcount == 0:

        db.rollback()

        raise HTTPException(
            status_code=429,
            detail=f"Daily {feature} limit reached for {plan} plan."
        )

    db.commit()


@router.get("/status")
def plan_status(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    plan = get_effective_plan(user)

    usage = {}

    for feature, limit in PLAN_LIMITS[plan].items():

        record = db.query(DailyUsage).filter_by(
            user_id=user.id,
            day=get_today(),
            feature=feature
        ).first()

        used = record.used if record else 0

        usage[feature] = {
            "used": used,
            "limit": limit,
            "remaining": max(0, limit - used)
        }

    return {
        "plan": plan,
        "plan_expires_at": user.plan_expires_at,
        "usage": usage
    }
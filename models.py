from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy import ForeignKey, Text
from datetime import datetime, timezone

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default="employee")
    plan = Column(String(30), default="free")
    plan_expires_at = Column(DateTime, nullable=True)

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )


class SecurityEvent(Base):
    __tablename__ = "security_events"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    event_type = Column(String(100))
    severity = Column(String(30))
    action = Column(String(50))
    description = Column(Text)

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    plan = Column(String(30))
    amount_paise = Column(Integer)

    razorpay_order_id = Column(
        String(255),
        unique=True
    )

    razorpay_payment_id = Column(
        String(255),
        unique=True,
        nullable=True
    )

    status = Column(String(30), default="pending")

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )
class LoginSession(Base):
    __tablename__ = "login_sessions"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    token_hash = Column(
        String(64),
        unique=True,
        nullable=False
    )

    expires_at = Column(DateTime, nullable=False)
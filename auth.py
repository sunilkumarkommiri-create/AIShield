import bcrypt
import secrets
import hashlib

from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException
from fastapi import Request, Response
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import get_db
from models import User, LoginSession

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=72)


class LoginRequest(BaseModel):
    email: str
    password: str


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def hash_token(token):
    return hashlib.sha256(token.encode()).hexdigest()


def get_current_user(
    request: Request,
    db: Session = Depends(get_db)
):
    token = request.cookies.get("aishield_session")

    if not token:
        raise HTTPException(401, "Please log in")

    session = db.query(LoginSession).filter(
        LoginSession.token_hash == hash_token(token),
        LoginSession.expires_at > utc_now()
    ).first()

    if not session:
        raise HTTPException(401, "Invalid or expired session")

    user = db.get(User, session.user_id)

    if not user:
        raise HTTPException(401, "User not found")

    return user


@router.post("/register", status_code=201)
def register(
    data: RegisterRequest,
    db: Session = Depends(get_db)
):
    email = data.email.strip().lower()

    if "@" not in email or len(email.split("@")) != 2:
        raise HTTPException(400, "Invalid email address")

    password = data.password.encode("utf-8")

    if len(password) > 72:
        raise HTTPException(400, "Password is too long")

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:
        raise HTTPException(409, "Email already registered")

    password_hash = bcrypt.hashpw(
        password,
        bcrypt.gensalt()
    ).decode()

    user = User(
        name=data.name.strip(),
        email=email,
        password_hash=password_hash,
        role="employee",
        plan="free"
    )

    db.add(user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Email already registered")

    return {
        "message": "Registration successful",
        "name": user.name,
        "email": user.email,
        "plan": user.plan
    }


@router.post("/login")
def login(
    data: LoginRequest,
    response: Response,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.email == data.email.strip().lower()
    ).first()

    password = data.password.encode("utf-8")

    if (
        not user
        or len(password) > 72
        or not bcrypt.checkpw(
            password,
            user.password_hash.encode()
        )
    ):
        raise HTTPException(401, "Invalid email or password")

    token = secrets.token_urlsafe(32)

    session = LoginSession(
        user_id=user.id,
        token_hash=hash_token(token),
        expires_at=utc_now() + timedelta(hours=8)
    )

    db.add(session)
    db.commit()

    response.set_cookie(
        key="aishield_session",
        value=token,
        httponly=True,
        samesite="strict",
        max_age=28800
    )

    return {
        "message": "Login successful",
        "name": user.name,
        "role": user.role,
        "plan": user.plan
    }


@router.get("/me")
def profile(user: User = Depends(get_current_user)):
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "plan": user.plan
    }


@router.post("/logout")
def logout(
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    token = request.cookies.get("aishield_session")

    if token:
        db.query(LoginSession).filter(
            LoginSession.token_hash == hash_token(token)
        ).delete()

        db.commit()

    response.delete_cookie("aishield_session")

    return {"message": "Logged out successfully"}
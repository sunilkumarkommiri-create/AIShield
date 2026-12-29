import os
import hmac
import hashlib
import uuid
import razorpay

from datetime import datetime, timedelta, timezone
from pathlib import Path
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db
from models import User, Payment
from auth import get_current_user


load_dotenv(Path(__file__).with_name(".env"))


router = APIRouter(
    prefix="/payments",
    tags=["Razorpay Payments"]
)


KEY_ID = os.getenv("RAZORPAY_KEY_ID", "")
KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET", "")

PREMIUM_AMOUNT = 49900


def get_razorpay_client():

    if not KEY_ID.startswith("rzp_test_") or not KEY_SECRET:

        raise HTTPException(
            status_code=503,
            detail="Razorpay test credentials are missing."
        )

    return razorpay.Client(
        auth=(KEY_ID, KEY_SECRET)
    )


class PaymentVerification(BaseModel):

    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str


@router.post("/create-order")
def create_order(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    client = get_razorpay_client()

    try:

        order = client.order.create({
            "amount": PREMIUM_AMOUNT,
            "currency": "INR",
            "receipt": "ash_" + uuid.uuid4().hex
        })

    except Exception:

        raise HTTPException(
            status_code=502,
            detail="Unable to create Razorpay order."
        )

    payment = Payment(
        user_id=user.id,
        plan="premium",
        amount_paise=PREMIUM_AMOUNT,
        razorpay_order_id=order["id"],
        status="pending"
    )

    db.add(payment)
    db.commit()

    return {
        "order_id": order["id"],
        "amount": PREMIUM_AMOUNT,
        "currency": "INR",
        "key_id": KEY_ID,
        "plan": "premium",
        "duration_days": 30,
        "mode": "test"
    }


@router.post("/verify")
def verify_payment(
    data: PaymentVerification,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    client = get_razorpay_client()

    payment = db.query(Payment).filter(
        Payment.razorpay_order_id == data.razorpay_order_id,
        Payment.user_id == user.id
    ).first()

    if not payment:

        raise HTTPException(
            status_code=404,
            detail="Payment order not found."
        )

    signature_message = (
        payment.razorpay_order_id
        + "|"
        + data.razorpay_payment_id
    )

    expected_signature = hmac.new(
        KEY_SECRET.encode(),
        signature_message.encode(),
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(
        expected_signature,
        data.razorpay_signature
    ):

        raise HTTPException(
            status_code=400,
            detail="Invalid payment signature."
        )

    if payment.status == "paid":

        if payment.razorpay_payment_id != data.razorpay_payment_id:

            raise HTTPException(
                status_code=409,
                detail="Order already fulfilled."
            )

        return {
            "status": "already_verified",
            "message": "Payment was already processed."
        }

    try:

        details = client.payment.fetch(
            data.razorpay_payment_id
        )

    except Exception:

        raise HTTPException(
            status_code=502,
            detail="Unable to verify payment with Razorpay."
        )

    if (
        details.get("status") != "captured"
        or details.get("order_id") != payment.razorpay_order_id
        or details.get("amount") != payment.amount_paise
        or details.get("currency") != "INR"
        or details.get("amount_refunded", 0) != 0
    ):

        raise HTTPException(
            status_code=400,
            detail="Payment is not valid or not captured."
        )

    updated = db.query(Payment).filter(
        Payment.id == payment.id,
        Payment.status == "pending"
    ).update({
        "status": "paid",
        "razorpay_payment_id": data.razorpay_payment_id
    }, synchronize_session=False)

    if updated != 1:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Order already processed or unavailable."
        )

    db.refresh(user)

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    expiry = user.plan_expires_at

    if expiry and expiry.tzinfo is not None:
        expiry = expiry.astimezone(
            timezone.utc
        ).replace(tzinfo=None)

    start_date = now

    if user.plan == "premium" and expiry and expiry > now:
        start_date = expiry

    user.plan = "premium"

    user.plan_expires_at = start_date + timedelta(days=30)

    db.commit()

    return {
        "status": "success",
        "message": "Premium plan activated successfully.",
        "plan": user.plan,
        "expires_at": user.plan_expires_at.isoformat(),
        "mode": "test"
    }
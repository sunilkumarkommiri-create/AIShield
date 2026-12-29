import os
import bcrypt

from collections import deque
from time import monotonic
from threading import Lock

from fastapi.responses import JSONResponse

from database import SessionLocal
from models import User


def configure_cloud_demo(app):

    if not os.getenv("RENDER_SERVICE_ID"):
        return

    admin_password = os.getenv("DEMO_ADMIN_PASSWORD", "")

    if not 12 <= len(admin_password.encode()) <= 72:

        raise RuntimeError(
            "Valid demo admin password required."
        )

    db = SessionLocal()

    try:

        admin = db.query(User).filter_by(
            email="admin@example.com"
        ).first()

        if admin is None:

            admin = User(
                name="AIShield Admin",
                email="admin@example.com",
                password_hash=bcrypt.hashpw(
                    admin_password.encode(),
                    bcrypt.gensalt()
                ).decode(),
                role="admin",
                plan="free"
            )

            db.add(admin)
            db.commit()

        elif admin.role != "admin":

            raise RuntimeError(
                "Demo admin account conflict."
            )

    finally:

        db.close()

    limits = {

        "/auth/register": (20, 86400),

        "/auth/login": (60, 600),

        "/ai/chat": (240, 86400),

        "/documents/scan": (60, 86400),

        "/security/scan": (150, 86400),

        "/payments/create-order": (20, 86400),

        "/payments/verify": (60, 86400)

    }

    requests_history = {
        path: deque()
        for path in limits
    }

    lock = Lock()

    public_origin = os.getenv(
        "RENDER_EXTERNAL_URL", ""
    ).rstrip("/")

    @app.middleware("http")
    async def protect_public_demo(request, call_next):

        path = request.url.path.rstrip("/")

        if request.method == "POST":

            origin = request.headers.get("origin")

            fetch_site = request.headers.get(
                "sec-fetch-site"
            )

            if (
                fetch_site == "cross-site"
                or (
                    origin
                    and public_origin
                    and origin.rstrip("/") != public_origin
                )
            ):

                return JSONResponse(
                    status_code=403,
                    content={
                        "detail": "Cross-site request blocked."
                    }
                )

            if path in limits:

                max_requests, window = limits[path]

                now = monotonic()

                with lock:

                    history = requests_history[path]

                    while history and history[0] <= now - window:
                        history.popleft()

                    if len(history) >= max_requests:

                        return JSONResponse(
                            status_code=429,
                            content={
                                "detail": "Demo request limit reached."
                            }
                        )

                    history.append(now)

        response = await call_next(request)

        response.headers["Cache-Control"] = "no-store"

        for index, (name, value) in enumerate(
            response.raw_headers
        ):

            if name.lower() == b"set-cookie":

                attributes = [
                    item.strip().lower()
                    for item in value.split(b";")[1:]
                ]

                if b"secure" not in attributes:

                    response.raw_headers[index] = (
                        name,
                        value + b"; Secure"
                    )

        return response
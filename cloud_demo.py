import os
import bcrypt
import base64
import hmac

from fastapi.responses import JSONResponse

from database import SessionLocal
from models import User


def configure_cloud_demo(app):

    if not os.getenv("RENDER_SERVICE_ID"):
        return

    demo_password = os.getenv("DEMO_ACCESS_PASSWORD", "")
    admin_password = os.getenv("DEMO_ADMIN_PASSWORD", "")

    if len(demo_password) < 16:
        raise RuntimeError("Strong demo access password required.")

    if not 12 <= len(admin_password.encode()) <= 72:
        raise RuntimeError("Valid demo admin password required.")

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

            raise RuntimeError("Demo admin account conflict.")

    finally:

        db.close()

    expected = base64.b64encode(
        f"judge:{demo_password}".encode()
    )

    @app.middleware("http")
    async def protect_demo(request, call_next):

        if (
            request.url.path == "/health"
            and request.method == "GET"
        ):
            return await call_next(request)

        authorization = request.headers.get(
            "authorization", ""
        )

        scheme, _, token = authorization.partition(" ")

        allowed = (
            scheme.lower() == "basic"
            and hmac.compare_digest(
                token.encode(),
                expected
            )
        )

        if not allowed:

            return JSONResponse(
                status_code=401,
                content={"detail": "Demo access required"},
                headers={
                    "WWW-Authenticate": 'Basic realm="AIShield Demo"',
                    "Cache-Control": "no-store"
                }
            )

        response = await call_next(request)

        response.headers["Cache-Control"] = "no-store"

        return response
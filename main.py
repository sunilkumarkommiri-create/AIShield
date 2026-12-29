from cloud_demo import configure_cloud_demo
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pathlib import Path
from sqlalchemy import inspect

from database import engine, Base
import models

from auth import router as auth_router
from security_routes import router as security_router
from ai_routes import router as ai_router
from document_routes import router as document_router
from admin_routes import router as admin_router
from payment_routes import router as payment_router
from plan_guard import router as plan_router


Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="AIShield",
    description="Secure Generative AI Workspace",
    version="1.0.0"
)


app.include_router(auth_router)
app.include_router(security_router)
app.include_router(ai_router)
app.include_router(document_router)
app.include_router(admin_router)
app.include_router(payment_router)
app.include_router(plan_router)


@app.get("/")
def home():
    return FileResponse(
        Path(__file__).parent / "templates" / "index.html"
    )


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "AIShield"
    }


@app.get("/database/status")
def database_status():
    inspector = inspect(engine)

    return {
        "status": "Database connected successfully",
        "tables": inspector.get_table_names()
    }


@app.get("/workspace")
def workspace():
    return FileResponse(
        Path(__file__).parent / "templates" / "workspace.html"
    )


@app.get("/pricing")
def pricing():
    return FileResponse(
        Path(__file__).parent / "templates" / "pricing.html"
    )


@app.get("/portal")
def portal():
    return FileResponse(
        Path(__file__).parent / "templates" / "portal.html"
    )
configure_cloud_demo(app)
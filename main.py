from fastapi import FastAPI
from sqlalchemy import inspect

from database import engine, Base
import models
from auth import router as auth_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AIShield 360",
    description="Secure Generative AI Workspace",
    version="1.0.0"
)

app.include_router(auth_router)


@app.get("/")
def home():
    return {
        "project": "AIShield 360",
        "team": "SPIRIT",
        "status": "Running successfully"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/database/status")
def database_status():
    inspector = inspect(engine)

    return {
        "status": "Database connected successfully",
        "tables": inspector.get_table_names()
    }
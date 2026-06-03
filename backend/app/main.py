import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api import (
    absences,
    auth,
    contracts,
    dashboard,
    documents,
    events,
    personnel,
    positions,
    reports,
    units,
    users,
)
from app.config import settings
from app.database import Base, engine
from app.initial_data import seed_initial_data
from app.scheduler import start_scheduler, stop_scheduler

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")


async def _migrate_schema(conn) -> None:
    """
    Idempotent in-place migrations for column additions that ``create_all``
    cannot handle on existing tables. PostgreSQL's ``IF NOT EXISTS`` keeps
    this safe to run on every startup.
    """
    from sqlalchemy import text
    statements = [
        "ALTER TABLE personnel ADD COLUMN IF NOT EXISTS vos_code VARCHAR(20)",
        "ALTER TABLE personnel ADD COLUMN IF NOT EXISTS shpk_code VARCHAR(30)",
        "ALTER TABLE users ADD COLUMN IF NOT EXISTS password_changed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()",
        # Two-branch hierarchy (cadets vs permanent staff).
        "DO $$ BEGIN CREATE TYPE unittype AS ENUM ('INSTITUTE','COMMAND','FACULTY','DEPARTMENT','COURSE','GROUP','BATTALION'); EXCEPTION WHEN duplicate_object THEN NULL; END $$",
        "ALTER TABLE units ADD COLUMN IF NOT EXISTS unit_type unittype NOT NULL DEFAULT 'DEPARTMENT'",
        "DO $$ BEGIN CREATE TYPE personnelcategory AS ENUM ('PERMANENT','CADET'); EXCEPTION WHEN duplicate_object THEN NULL; END $$",
        "ALTER TABLE personnel ADD COLUMN IF NOT EXISTS category personnelcategory NOT NULL DEFAULT 'PERMANENT'",
    ]
    for stmt in statements:
        await conn.execute(text(stmt))


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await _migrate_schema(conn)

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    await seed_initial_data()
    start_scheduler()
    try:
        yield
    finally:
        stop_scheduler()


app = FastAPI(title="KADRY API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:80",
        "http://localhost",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(units.router)
app.include_router(positions.router)
app.include_router(personnel.router)
app.include_router(absences.router)
app.include_router(events.router)
app.include_router(documents.router)
app.include_router(contracts.router)
app.include_router(dashboard.router)
app.include_router(reports.router)


@app.get("/", tags=["root"])
async def root() -> dict[str, str]:
    return {
        "name": "KADRY",
        "description": "Програмний модуль автоматизованого обліку та контролю кадрових ресурсів",
        "version": "1.0.0",
        "docs": "/docs",
    }


os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

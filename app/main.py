
import sys
from pathlib import Path
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlmodel import Session
from apscheduler.schedulers.background import BackgroundScheduler

from app.database import create_db_and_tables, boostrapt_db, engine
from app.routers import (
    customers,
    devices_ws,
    plan,
    membership,
    attendance,
    sale,
    payment,
    cash,
    fingerprint,
    capture,
    events,
)
from app.services.jobs import expire_memberships


# =========================================================
# RUTAS
# =========================================================

if getattr(sys, "frozen", False):
    RESOURCE_DIR = Path(sys._MEIPASS)
else:
    RESOURCE_DIR = Path(__file__).resolve().parent.parent

FRONTEND_DIR = RESOURCE_DIR / "frontend" / "browser"
MEDIA_DIR = RESOURCE_DIR / "media"
CAPTURES_DIR = MEDIA_DIR / "captures"

CAPTURES_DIR.mkdir(parents=True, exist_ok=True)


# =========================================================
# SCHEDULER
# =========================================================

scheduler = BackgroundScheduler()


def job_expire():
    try:
        with Session(engine) as session:
            expire_memberships(session)
            print(f"[{datetime.now()}] Job ejecutado: membresías revisadas")

    except Exception as e:
        print(f"[{datetime.now()}] Error en job_expire: {e}")


# =========================================================
# LIFESPAN
# =========================================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    # create_db_and_tables()
    # boostrapt_db()

    # scheduler.add_job(job_expire, "cron", hour=6, minute=0)
    # scheduler.start()

    job_expire()

    yield

    # scheduler.shutdown()


# =========================================================
# FASTAPI
# =========================================================

app = FastAPI(lifespan=lifespan)


# =========================================================
# CORS
# =========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:4200",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# ROUTERS
# =========================================================

app.include_router(customers.router)
app.include_router(plan.router)
app.include_router(membership.router)
app.include_router(attendance.router)
app.include_router(sale.router)
app.include_router(payment.router)
app.include_router(cash.router)
app.include_router(events.router)
app.include_router(devices_ws.router)
app.include_router(fingerprint.router)
app.include_router(capture.router)


# =========================================================
# STATIC FILES
# =========================================================

app.mount(
    "/media",
    StaticFiles(directory=str(MEDIA_DIR)),
    name="media",
)


app.mount(
    "/",
    StaticFiles(
        directory=str(FRONTEND_DIR),
        html=True,
    ),
    name="frontend",
)

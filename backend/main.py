"""FastAPI app. Run from the repo root: uvicorn backend.main:app --reload"""
import os
import sqlite3
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from backend import crud
from backend.database import init_db
from backend.routes import router
from backend.scheduler import run_all_checks, start_scheduler, stop_scheduler

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")


def seed_services():
    """Hosted free tiers wipe the database on restart. If SEED_HOSTS is set
    (example: "example.com,github.com,expired.badssl.com:443") and the database is
    empty, add those hosts again. Returns True if it added anything."""
    hosts = os.environ.get("SEED_HOSTS", "").strip()
    if not hosts or crud.list_services():
        return False
    added = False
    for item in hosts.split(","):
        host, _, port = item.strip().lower().partition(":")
        if not host:
            continue
        try:
            crud.add_service(host, int(port) if port else 443)
            added = True
        except (sqlite3.IntegrityError, ValueError):
            pass
    return added


@asynccontextmanager
async def lifespan(app):
    init_db()
    if seed_services():
        # first checks run in the background so startup is not blocked
        threading.Thread(target=run_all_checks, daemon=True).start()
    if os.environ.get("DISABLE_SCHEDULER") != "1":
        start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(title="TLSCHECK", lifespan=lifespan)
app.include_router(router)
# mounted LAST so the API routes above win
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

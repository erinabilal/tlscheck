"""FastAPI app. Run from the repo root: uvicorn backend.main:app --reload"""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from backend.database import init_db
from backend.routes import router
from backend.scheduler import start_scheduler, stop_scheduler

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")


@asynccontextmanager
async def lifespan(app):
    init_db()
    if os.environ.get("DISABLE_SCHEDULER") != "1":
        start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(title="TLSCHECK", lifespan=lifespan)
app.include_router(router)
# mounted LAST so the API routes above win
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
import os

from app.core.config import settings
from app.core.db import init_db
from app.routers import tasks, ingest, pages

app = FastAPI(title=settings.APP_NAME)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database Init
@app.on_event("startup")
def on_startup():
    init_db()

# Routers
app.include_router(tasks.router, prefix="/api")
app.include_router(ingest.router, prefix="/api")
app.include_router(pages.router)

# Static & Templates (Placeholder for now)
static_dir = os.path.join(settings.BASE_DIR, "app/static")
if not os.path.exists(static_dir):
    os.makedirs(static_dir)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

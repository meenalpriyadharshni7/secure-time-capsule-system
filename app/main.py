from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.database import Base, engine
import logging
import os

# Import models
import models.user
import models.capsule
import models.reminder
import models.notification
import models.streak

# Routers
from routes.auth import router as auth_router
from routes.reminders import router as reminder_router
from routes.capsules import router as capsule_router
from routes.notifications import router as notification_router
from routes.dashboard import router as dashboard_router

# Scheduler
from core.scheduler import start_scheduler
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

app = FastAPI(
    title="Secure Time Capsule System",
    version="1.0.0",
)

# -------------------------------------------------
# CORS
# -------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------------------------
# Create DB Tables
# -------------------------------------------------
print("Registered Tables:", Base.metadata.tables.keys())
Base.metadata.create_all(bind=engine)

# -------------------------------------------------
# Include API Routers
# (These must come BEFORE frontend mount)
# -------------------------------------------------
app.include_router(auth_router)
app.include_router(reminder_router)
app.include_router(capsule_router)
app.include_router(notification_router)
app.include_router(dashboard_router)

# -------------------------------------------------
# Serve Frontend (ALL PAGES)
# -------------------------------------------------
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")

app.mount(
    "/",
    StaticFiles(directory=FRONTEND_DIR, html=True),
    name="frontend"
)

# -------------------------------------------------
# Start Scheduler
# -------------------------------------------------
@app.on_event("startup")
def startup_event():
    start_scheduler()
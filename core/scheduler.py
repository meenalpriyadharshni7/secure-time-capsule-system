from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session
from datetime import datetime, timezone
import asyncio
import logging

from app.database import SessionLocal
from models.reminder import Reminder
from models.notification import Notification
from services.email_service import send_email
from services.sms_service import send_sms
from routes.reminders import apply_recurrence


# -------------------------------------------------
# Configure Logging
# -------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

scheduler = BackgroundScheduler(timezone=timezone.utc)


# -------------------------------------------------
# Helper: Run async email safely
# -------------------------------------------------
def run_async_email(coro):
    try:
        asyncio.run(coro)
    except RuntimeError:
        # If event loop already exists
        loop = asyncio.get_event_loop()
        loop.create_task(coro)


# -------------------------------------------------
# Check Due Reminders
# -------------------------------------------------
def check_due_reminders():

    logging.info("⏳ Checking reminders...")

    db: Session = SessionLocal()
    now = datetime.now(timezone.utc)

    try:
        reminders = db.query(Reminder).filter(
            Reminder.scheduled_at <= now,
            Reminder.is_completed == False
        ).all()

        logging.info(f"Found {len(reminders)} due reminders")

        for reminder in reminders:

            logging.info(f"🔔 Reminder Triggered: {reminder.message}")

            user = reminder.user

            # -----------------------------
            # 1️⃣ Create In-App Notification
            # -----------------------------
            notification = Notification(
                user_id=user.id,
                reminder_id=reminder.id,
                message=reminder.message,
                is_read=False,
                created_at=now
            )
            db.add(notification)

            # -----------------------------
            # 2️⃣ Send Email
            # -----------------------------
            if user.email_notifications:
                try:
                    run_async_email(
                        send_email(
                            user.email,
                            "Reminder Alert",
                            f"Reminder: {reminder.message}"
                        )
                    )
                except Exception as e:
                    logging.error(f"Email error: {e}")

            # -----------------------------
            # 3️⃣ Send SMS
            # -----------------------------
            if (
                user.sms_notifications and
                user.is_phone_verified and
                user.phone_number
            ):
                try:
                    send_sms(
                        user.phone_number,
                        f"Reminder: {reminder.message}"
                    )
                except Exception as e:
                    logging.error(f"SMS error: {e}")

            # -----------------------------
            # 4️⃣ Recurrence Handling
            # -----------------------------
            apply_recurrence(reminder)

        db.commit()

    except Exception as e:
        logging.error(f"Scheduler error: {e}")
        db.rollback()

    finally:
        db.close()


# -------------------------------------------------
# Start Scheduler
# -------------------------------------------------
def start_scheduler():

    if not scheduler.running:

        scheduler.add_job(
            check_due_reminders,
            "interval",
            seconds=30,
            id="reminder_job",
            replace_existing=True
        )

        scheduler.start()
        logging.info("🚀 Background Scheduler Started Safely")
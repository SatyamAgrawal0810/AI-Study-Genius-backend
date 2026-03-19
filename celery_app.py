from celery import Celery
from dotenv import load_dotenv
import os

load_dotenv()

celery_app = Celery(
    "study_genius",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0",
    include=["tasks.notification_tasks", "tasks.streak_tasks", "tasks.badge_tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=True,
    beat_schedule={
        # Har raat 11:59 pe streak check karo
        "check-streaks-daily": {
            "task": "tasks.streak_tasks.check_all_streaks",
            "schedule": 86400.0,  # 24 hours
        },
        # Har ghante reminder check karo
        "send-reminders-hourly": {
            "task": "tasks.notification_tasks.send_exam_reminders",
            "schedule": 3600.0,  # 1 hour
        },
    }
)
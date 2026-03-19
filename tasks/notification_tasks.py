from celery_app import celery_app
from database.connection import SessionLocal
from database.models import User
from datetime import datetime

@celery_app.task
def send_exam_reminders():
    """Exam date ke hisab se reminders bhejo"""
    db = SessionLocal()
    try:
        users = db.query(User).all()
        reminders_sent = 0
        for user in users:
            # Yahan email/notification logic add kar sakte ho
            print(f"📢 Reminder sent to {user.email}")
            reminders_sent += 1
        return f"Reminders sent: {reminders_sent}"
    finally:
        db.close()

@celery_app.task
def send_welcome_email(user_id: int, user_email: str, user_name: str):
    """Naye user ko welcome email bhejo"""
    print(f"📧 Welcome email sent to {user_name} ({user_email})")
    return {"status": "sent", "to": user_email}

@celery_app.task
def send_achievement_notification(user_id: int, badge_name: str):
    """Badge milne pe notification bhejo"""
    print(f"🏅 Achievement notification: User {user_id} earned {badge_name}")
    return {"status": "sent", "badge": badge_name}
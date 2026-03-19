from celery_app import celery_app
from database.connection import SessionLocal
from database.models import Streak, User
from datetime import datetime, timedelta

@celery_app.task
def check_all_streaks():
    """Roz raat ko sabke streaks check karo"""
    db = SessionLocal()
    try:
        streaks = db.query(Streak).all()
        reset_count = 0
        for streak in streaks:
            if streak.last_study_date:
                last_date = streak.last_study_date.date()
                today = datetime.utcnow().date()
                # 2 din se zyada gap hua toh streak reset
                if (today - last_date).days > 1:
                    streak.current_streak = 0
                    reset_count += 1
        db.commit()
        return f"Streaks checked. {reset_count} streaks reset."
    finally:
        db.close()

@celery_app.task
def update_user_streak(user_id: int):
    """Ek user ki streak update karo"""
    db = SessionLocal()
    try:
        streak = db.query(Streak).filter(Streak.user_id == user_id).first()
        if streak:
            print(f"🔥 Streak updated for user {user_id}: {streak.current_streak} days")
            return {"user_id": user_id, "streak": streak.current_streak}
        return {"user_id": user_id, "streak": 0}
    finally:
        db.close()
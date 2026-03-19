from celery_app import celery_app
from database.connection import SessionLocal
from database.badges_db import check_and_award_badges

@celery_app.task
def check_badges_for_user(user_id: int):
    """User ke liye badges check karo"""
    db = SessionLocal()
    try:
        new_badges = check_and_award_badges(db, user_id)
        if new_badges:
            print(f"🏅 New badges for user {user_id}: {new_badges}")
        return {"user_id": user_id, "new_badges": len(new_badges)}
    finally:
        db.close()

@celery_app.task
def check_all_badges():
    """Sabke badges check karo"""
    db = SessionLocal()
    try:
        from database.models import User
        users = db.query(User).all()
        total_badges = 0
        for user in users:
            badges = check_and_award_badges(db, user.id)
            total_badges += len(badges)
        return f"Total new badges awarded: {total_badges}"
    finally:
        db.close()
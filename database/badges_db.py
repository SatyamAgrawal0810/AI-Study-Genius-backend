from sqlalchemy.orm import Session
from database.models import Badge, Streak, User
from datetime import datetime, timedelta

# Badge definitions
BADGES = {
    "first_login":      {"name": "Welcome! 🎉",        "icon": "🎉", "desc": "First login"},
    "first_test":       {"name": "Test Taker 📝",       "icon": "📝", "desc": "First MCQ test"},
    "perfect_score":    {"name": "Perfect! 💯",         "icon": "💯", "desc": "100% score"},
    "streak_3":         {"name": "3 Day Streak 🔥",     "icon": "🔥", "desc": "3 days streak"},
    "streak_7":         {"name": "Week Warrior ⚡",     "icon": "⚡", "desc": "7 days streak"},
    "streak_30":        {"name": "Monthly Master 👑",   "icon": "👑", "desc": "30 days streak"},
    "topics_5":         {"name": "Explorer 🗺️",        "icon": "🗺️", "desc": "5 topics studied"},
    "topics_10":        {"name": "Scholar 📚",          "icon": "📚", "desc": "10 topics studied"},
    "points_100":       {"name": "Century 💪",          "icon": "💪", "desc": "100 points earned"},
    "points_500":       {"name": "High Achiever 🚀",    "icon": "🚀", "desc": "500 points earned"},
    "points_1000":      {"name": "Legend 🌟",           "icon": "🌟", "desc": "1000 points earned"},
}

def check_and_award_badges(db: Session, user_id: int):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return []

    new_badges = []
    existing_badges = [b.badge_name for b in db.query(Badge).filter(Badge.user_id == user_id).all()]

    # Points badges
    if user.total_points >= 100 and "points_100" not in existing_badges:
        new_badges.append("points_100")
    if user.total_points >= 500 and "points_500" not in existing_badges:
        new_badges.append("points_500")
    if user.total_points >= 1000 and "points_1000" not in existing_badges:
        new_badges.append("points_1000")

    # Award new badges
    awarded = []
    for badge_key in new_badges:
        badge_info = BADGES[badge_key]
        badge = Badge(
            user_id=user_id,
            badge_name=badge_key,
            badge_icon=badge_info["icon"],
            badge_description=badge_info["desc"]
        )
        db.add(badge)
        awarded.append(badge_info)

    db.commit()
    return awarded

def get_user_badges(db: Session, user_id: int):
    return db.query(Badge).filter(Badge.user_id == user_id).all()

def update_streak(db: Session, user_id: int):
    streak = db.query(Streak).filter(Streak.user_id == user_id).first()
    today = datetime.utcnow().date()

    if not streak:
        streak = Streak(user_id=user_id, current_streak=1, longest_streak=1)
        db.add(streak)
    else:
        last_date = streak.last_study_date.date() if streak.last_study_date else None

        if last_date == today:
            pass  # Already studied today
        elif last_date == today - timedelta(days=1):
            streak.current_streak += 1
            if streak.current_streak > streak.longest_streak:
                streak.longest_streak = streak.current_streak
        else:
            streak.current_streak = 1  # Reset streak

        streak.last_study_date = datetime.utcnow()
        streak.updated_at = datetime.utcnow()

    db.commit()
    return streak

def get_user_streak(db: Session, user_id: int):
    return db.query(Streak).filter(Streak.user_id == user_id).first()
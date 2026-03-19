from sqlalchemy.orm import Session
from database.models import User, Progress, TestResult, Bookmark, LeaderboardEntry
from auth.jwt_auth import hash_password, verify_password, create_access_token
from datetime import datetime

# User banao
def create_user(db: Session, name: str, email: str, password: str):
    # Check karo email already hai kya
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        return None

    hashed = hash_password(password)
    user = User(name=name, email=email, password=hashed)
    db.add(user)
    db.commit()
    db.refresh(user)

    # Leaderboard mein bhi add karo
    leaderboard = LeaderboardEntry(
        user_id=user.id,
        username=name,
        total_points=0
    )
    db.add(leaderboard)
    db.commit()

    return user

# Login karo
def login_user(db: Session, email: str, password: str):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return None
    if not verify_password(password, user.password):
        return None
    token = create_access_token({"sub": user.email})
    return {"token": token, "user": user}

# User dhundo
def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

# Progress save karo
def save_progress(db: Session, user_id: int, topic: str, status: str, percentage: float, time_spent: int):
    progress = db.query(Progress).filter(
        Progress.user_id == user_id,
        Progress.topic == topic
    ).first()

    if progress:
        progress.status = status
        progress.completion_percentage = percentage
        progress.time_spent += time_spent
        progress.last_studied = datetime.utcnow()
    else:
        progress = Progress(
            user_id=user_id,
            topic=topic,
            status=status,
            completion_percentage=percentage,
            time_spent=time_spent
        )
        db.add(progress)
    db.commit()
    return progress

# Test result save karo
def save_test_result(db: Session, user_id: int, topic: str, score: float, total: int, correct: int, time_taken: int):
    result = TestResult(
        user_id=user_id,
        topic=topic,
        score=score,
        total_questions=total,
        correct_answers=correct,
        time_taken=time_taken
    )
    db.add(result)

    # Points update karo
    user = db.query(User).filter(User.id == user_id).first()
    points_earned = correct
    user.total_points += points_earned

    # Level update karo
    if user.total_points >= 1000:
        user.level = "Expert"
    elif user.total_points >= 500:
        user.level = "Advanced"
    elif user.total_points >= 100:
        user.level = "Intermediate"

    # Leaderboard update karo
    leaderboard = db.query(LeaderboardEntry).filter(
        LeaderboardEntry.user_id == user_id
    ).first()
    if leaderboard:
        leaderboard.total_points = user.total_points
        leaderboard.topics_completed += 1

    db.commit()
    return result

# Leaderboard get karo
def get_leaderboard(db: Session):
    return db.query(LeaderboardEntry).order_by(
        LeaderboardEntry.total_points.desc()
    ).limit(10).all()

# User progress get karo
def get_user_progress(db: Session, user_id: int):
    return db.query(Progress).filter(Progress.user_id == user_id).all()

# User test results get karo
def get_user_test_results(db: Session, user_id: int):
    return db.query(TestResult).filter(TestResult.user_id == user_id).all()

# Bookmark save karo
def save_bookmark(db: Session, user_id: int, topic: str, content: str, content_type: str):
    bookmark = Bookmark(
        user_id=user_id,
        topic=topic,
        content=content,
        content_type=content_type
    )
    db.add(bookmark)
    db.commit()
    return bookmark

# Bookmarks get karo
def get_bookmarks(db: Session, user_id: int):
    return db.query(Bookmark).filter(Bookmark.user_id == user_id).all()
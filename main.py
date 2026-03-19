from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from langchain_groq import ChatGroq
from pydantic import BaseModel
from agents.syllabus_agent import analyze_syllabus
from agents.paper_agent import analyze_paper
from dotenv import load_dotenv
import os
from agents.topic_agent import analyze_topic
from agents.mcq_agent import generate_mcq
from agents.doubt_agent import solve_doubt
from agents.flashcard_agent import generate_flashcards
from agents.planner_agent import generate_plan
from agents.tutor_agent import tutor_explain, tutor_evaluate
from agents.predictor_agent import predict_exam
from agents.summarizer_agent import summarize_notes
from database.connection import init_db
from auth.jwt_auth import verify_token  # ← add karo
from database.connection import get_db  # ← add karo
from database.user_db import (         # ← add karo
    create_user, login_user,
    save_progress, save_test_result,
    get_leaderboard, get_user_progress,
    get_user_test_results, save_bookmark,
    get_bookmarks, get_user_by_email
)
from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException, Header
from agents.mindmap_agent import generate_mindmap
from agents.mockinterview_agent import generate_interview, evaluate_answer
from agents.weaktopic_agent import detect_weak_topics 
from agents.gradepredictor_agent import predict_grade
from agents.conceptconnector_agent import connect_concepts
from tools.pdf_tool import generate_pdf   # ← add
from fastapi.responses import StreamingResponse
from agents.studybuddy_agent import chat_with_buddy
from database.badges_db import (   # ← add
    check_and_award_badges,
    get_user_badges,
    update_streak,
    get_user_streak
)
from fastapi import WebSocket, WebSocketDisconnect  # ← update
from tools.websocket_manager import manager          # ← add
try:
    from database.redis_db import (
        create_battle_room, get_battle_room,
        update_battle_room, create_study_group,
        get_study_group, update_study_group,
        set_cache, get_cache, test_redis
    )
    REDIS_AVAILABLE = True
except Exception:
    REDIS_AVAILABLE = False
from agents.mcq_agent import generate_mcq
import uuid

try:
    from celery_app import celery_app
    from tasks.notification_tasks import send_welcome_email
    from tasks.badge_tasks import check_badges_for_user
    from tasks.streak_tasks import update_user_streak
    CELERY_AVAILABLE = True
except Exception:
    CELERY_AVAILABLE = False

load_dotenv()

app = FastAPI(title="AI Study Genius 🎓")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000","https://ai-study-genius-frontend.vercel.app"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model="llama-3.3-70b-versatile",
    temperature=0.7
)

# Request Models
class SyllabusRequest(BaseModel):
    syllabus: str
    language: str = "English"

class PaperRequest(BaseModel):
    paper: str
    language: str = "English"

class TopicRequest(BaseModel):
    topic: str
    language: str = "English"

class MCQRequest(BaseModel):
    topic: str
    num_questions: int = 5
    difficulty: str = "Medium"
    language: str = "English"

class DoubtRequest(BaseModel):
    doubt: str
    language: str = "English"

class FlashcardRequest(BaseModel):
    topic: str
    num_cards: int = 10
    language: str = "English"

class PlannerRequest(BaseModel):
    syllabus: str
    exam_date: str
    daily_hours: int = 4
    language: str = "English"

class TutorExplainRequest(BaseModel):
    topic: str
    level: str = "Beginner"
    language: str = "English"

class TutorEvaluateRequest(BaseModel):
    question: str
    student_answer: str
    correct_answer: str
    language: str = "English"

class PredictorRequest(BaseModel):
    syllabus: str
    exam_type: str = "University"
    language: str = "English"

class SummarizerRequest(BaseModel):
    notes: str
    style: str = "Concise"
    language: str = "English"

class SignupRequest(BaseModel):
    name: str
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

class ProgressRequest(BaseModel):
    topic: str
    status: str
    percentage: float
    time_spent: int

class TestResultRequest(BaseModel):
    topic: str
    score: float
    total_questions: int
    correct_answers: int
    time_taken: int

class BookmarkRequest(BaseModel):
    topic: str
    content: str
    content_type: str = "note"

class MindmapRequest(BaseModel):
    topic: str
    language: str = "English"

class InterviewRequest(BaseModel):
    topic: str
    level: str = "Beginner"
    num_questions: int = 5
    language: str = "English"

class EvaluateAnswerRequest(BaseModel):
    question: str
    ideal_answer: str
    student_answer: str
    language: str = "English"

class WeakTopicRequest(BaseModel):
    test_history: list
    language: str = "English"

class GradePredictorRequest(BaseModel):
    study_data: dict
    language: str = "English"

class ConceptConnectorRequest(BaseModel):
    topic1: str
    topic2: str
    language: str = "English"

class PDFRequest(BaseModel):
    title: str
    content: dict
    pdf_type: str = "notes"

class StudyBuddyRequest(BaseModel):
    message: str
    chat_history: list = []
    language: str = "English"


def get_current_user(authorization: str = Header(None), db: Session = Depends(get_db)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Token missing")
    token = authorization.replace("Bearer ", "")
    email = verify_token(token)
    if not email:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

# Routes

@app.get("/")
def home():
    return {"message": "AI Study Genius Backend Ready! 🎓"}

@app.get("/test")
def test_llm():
    response = llm.invoke("Say 'AI Study Genius is Ready!'")
    return {"response": response.content}

@app.post("/analyze-syllabus")
def analyze_syllabus_route(request: SyllabusRequest):
    result = analyze_syllabus(request.syllabus, request.language)
    return {"result": result}

@app.post("/analyze-paper")
def analyze_paper_route(request: PaperRequest):
    result = analyze_paper(request.paper, request.language)
    return {"result": result}

@app.post("/analyze-topic")
def analyze_topic_route(request: TopicRequest):
    result = analyze_topic(request.topic, request.language)
    return {"result": result}

@app.post("/generate-mcq")
def generate_mcq_route(request: MCQRequest):
    result = generate_mcq(
        request.topic,
        request.num_questions,
        request.difficulty,
        request.language
    )
    return {"questions": result}

@app.post("/solve-doubt")
def solve_doubt_route(request: DoubtRequest):
    result = solve_doubt(request.doubt, request.language)
    return {"result": result}

@app.post("/generate-flashcards")
def generate_flashcards_route(request: FlashcardRequest):
    result = generate_flashcards(
        request.topic,
        request.num_cards,
        request.language
    )
    return {"flashcards": result}

@app.post("/generate-plan")
def generate_plan_route(request: PlannerRequest):
    result = generate_plan(
        request.syllabus,
        request.exam_date,
        request.daily_hours,
        request.language
    )
    return {"plan": result}

@app.post("/tutor/explain")
def tutor_explain_route(request: TutorExplainRequest):
    result = tutor_explain(request.topic, request.level, request.language)
    return {"result": result}

@app.post("/tutor/evaluate")
def tutor_evaluate_route(request: TutorEvaluateRequest):
    result = tutor_evaluate(
        request.question,
        request.student_answer,
        request.correct_answer,
        request.language
    )
    return {"result": result}

@app.post("/predict-exam")
def predict_exam_route(request: PredictorRequest):
    result = predict_exam(request.syllabus, request.exam_type, request.language)
    return {"result": result}

@app.post("/summarize-notes")
def summarize_notes_route(request: SummarizerRequest):
    result = summarize_notes(request.notes, request.style, request.language)
    return {"result": result}

@app.on_event("startup")
def startup_event():
    init_db()
    print("✅ Database Tables Created!")

@app.post("/auth/signup")
def signup(request: SignupRequest, db: Session = Depends(get_db)):
    user = create_user(db, request.name, request.email, request.password)
    if not user:
        raise HTTPException(status_code=400, detail="Email already exists!")
    return {"message": "Account created!", "user": {"id": user.id, "name": user.name, "email": user.email}}

@app.post("/auth/login")
def login(request: LoginRequest, db: Session = Depends(get_db)):
    result = login_user(db, request.email, request.password)
    if not result:
        raise HTTPException(status_code=401, detail="Invalid email or password!")
    return {
        "token": result["token"],
        "user": {
            "id": result["user"].id,
            "name": result["user"].name,
            "email": result["user"].email,
            "level": result["user"].level,
            "total_points": result["user"].total_points
        }
    }

@app.get("/auth/me")
def get_me(current_user=Depends(get_current_user)):
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "level": current_user.level,
        "total_points": current_user.total_points,
        "streak_days": current_user.streak_days
    }

# ─── PROGRESS ROUTES ───────────────────────
@app.post("/progress/save")
def save_progress_route(request: ProgressRequest, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    result = save_progress(db, current_user.id, request.topic, request.status, request.percentage, request.time_spent)
    return {"message": "Progress saved!"}

@app.get("/progress/get")
def get_progress_route(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    progress = get_user_progress(db, current_user.id)
    return {"progress": [{"topic": p.topic, "status": p.status, "percentage": p.completion_percentage} for p in progress]}

# ─── TEST RESULT ROUTES ────────────────────
@app.post("/test/save-result")
def save_test_result_route(request: TestResultRequest, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    result = save_test_result(db, current_user.id, request.topic, request.score, request.total_questions, request.correct_answers, request.time_taken)
    return {"message": "Test result saved!", "points_earned": int(request.score * 10)}

@app.get("/test/history")
def get_test_history(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    results = get_user_test_results(db, current_user.id)
    return {"results": [{"topic": r.topic, "score": r.score, "correct": r.correct_answers, "total": r.total_questions} for r in results]}

# ─── LEADERBOARD ROUTES ────────────────────
@app.get("/leaderboard")
def get_leaderboard_route(db: Session = Depends(get_db)):
    leaders = get_leaderboard(db)
    return {"leaderboard": [{"rank": i+1, "username": l.username, "points": l.total_points} for i, l in enumerate(leaders)]}

# ─── BOOKMARK ROUTES ───────────────────────
@app.post("/bookmark/save")
def save_bookmark_route(request: BookmarkRequest, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    save_bookmark(db, current_user.id, request.topic, request.content, request.content_type)
    return {"message": "Bookmarked!"}

@app.get("/bookmark/get")
def get_bookmarks_route(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    bookmarks = get_bookmarks(db, current_user.id)
    return {"bookmarks": [{"topic": b.topic, "content": b.content, "type": b.content_type} for b in bookmarks]}

@app.post("/generate-mindmap")
def generate_mindmap_route(request: MindmapRequest):
    result = generate_mindmap(request.topic, request.language)
    return {"mindmap": result}

@app.post("/interview/generate")
def generate_interview_route(request: InterviewRequest):
    result = generate_interview(
        request.topic,
        request.level,
        request.num_questions,
        request.language
    )
    return {"result": result}

@app.post("/interview/evaluate")
def evaluate_answer_route(request: EvaluateAnswerRequest):
    result = evaluate_answer(
        request.question,
        request.ideal_answer,
        request.student_answer,
        request.language
    )
    return {"result": result}


@app.post("/detect-weak-topics")
def detect_weak_topics_route(request: WeakTopicRequest):
    result = detect_weak_topics(request.test_history, request.language)
    return {"result": result}

@app.post("/predict-grade")
def predict_grade_route(request: GradePredictorRequest):
    result = predict_grade(request.study_data, request.language)
    return {"result": result}

@app.post("/connect-concepts")
def connect_concepts_route(request: ConceptConnectorRequest):
    result = connect_concepts(request.topic1, request.topic2, request.language)
    return {"result": result}

@app.post("/export-pdf")
def export_pdf(request: PDFRequest):
    buffer = generate_pdf(request.title, request.content, request.pdf_type)
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename={request.title}.pdf"
        }
    )

@app.post("/study-buddy")
def study_buddy_route(request: StudyBuddyRequest):
    result = chat_with_buddy(
        request.message,
        request.chat_history,
        request.language
    )
    return {"reply": result}

@app.get("/badges/get")
def get_badges(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    badges = get_user_badges(db, current_user.id)
    return {"badges": [{"name": b.badge_name, "icon": b.badge_icon, "desc": b.badge_description} for b in badges]}

@app.post("/streak/update")
def update_streak_route(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    streak = update_streak(db, current_user.id)
    badges = check_and_award_badges(db, current_user.id)
    return {
        "current_streak": streak.current_streak,
        "longest_streak": streak.longest_streak,
        "new_badges": badges
    }

@app.get("/streak/get")
def get_streak_route(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    streak = get_user_streak(db, current_user.id)
    if not streak:
        return {"current_streak": 0, "longest_streak": 0}
    return {
        "current_streak": streak.current_streak,
        "longest_streak": streak.longest_streak
    }
@app.get("/redis-test")
def redis_test():
    if test_redis():
        return {"status": "Redis Connected! ✅"}
    return {"status": "Redis Not Connected! ❌"}

# ─── QUIZ BATTLE ROUTES ────────────────────
class BattleRoomRequest(BaseModel):
    topic: str
    num_questions: int = 10

@app.post("/battle/create")
def create_battle(request: BattleRoomRequest, current_user=Depends(get_current_user)):
    room_id = str(uuid.uuid4())[:8].upper()
    questions = generate_mcq(request.topic, request.num_questions, "Medium")
    room = create_battle_room(room_id, current_user.id, request.topic)
    room["questions"] = questions if isinstance(questions, list) else []
    update_battle_room(room_id, room)
    return {"room_id": room_id, "topic": request.topic, "join_code": room_id}

@app.get("/battle/join/{room_id}")
def join_battle(room_id: str, current_user=Depends(get_current_user)):
    room = get_battle_room(room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found!")
    if current_user.id not in room["players"]:
        room["players"].append(current_user.id)
        room["scores"][str(current_user.id)] = 0
        update_battle_room(room_id, room)
    return {"room": room, "message": "Joined successfully!"}

# ─── QUIZ BATTLE WEBSOCKET ─────────────────
@app.websocket("/ws/battle/{room_id}/{user_id}")
async def battle_websocket(websocket: WebSocket, room_id: str, user_id: int):
    await manager.connect(websocket, room_id, user_id)
    room = get_battle_room(room_id)

    # Notify everyone new player joined
    await manager.send_to_room(room_id, {
        "type": "player_joined",
        "user_id": user_id,
        "players_count": manager.get_room_users(room_id)
    })

    try:
        while True:
            data = await websocket.receive_json()

            if data["type"] == "start_game":
                room = get_battle_room(room_id)
                if room:
                    await manager.send_to_room(room_id, {
                        "type": "game_started",
                        "questions": room["questions"],
                        "total_questions": len(room["questions"])
                    })

            elif data["type"] == "submit_answer":
                room = get_battle_room(room_id)
                if room:
                    q_index = data.get("question_index", 0)
                    is_correct = data.get("is_correct", False)
                    if is_correct:
                        room["scores"][str(user_id)] = room["scores"].get(str(user_id), 0) + 10
                        update_battle_room(room_id, room)
                    await manager.send_to_room(room_id, {
                        "type": "score_update",
                        "scores": room["scores"],
                        "user_id": user_id
                    })

            elif data["type"] == "game_over":
                room = get_battle_room(room_id)
                if room:
                    winner = max(room["scores"], key=room["scores"].get) if room["scores"] else None
                    await manager.send_to_room(room_id, {
                        "type": "game_ended",
                        "final_scores": room["scores"],
                        "winner": winner
                    })

    except WebSocketDisconnect:
        manager.disconnect(websocket, room_id)
        await manager.send_to_room(room_id, {
            "type": "player_left",
            "user_id": user_id,
            "players_count": manager.get_room_users(room_id)
        })

# ─── STUDY GROUP ROUTES ────────────────────
class StudyGroupRequest(BaseModel):
    topic: str

@app.post("/group/create")
def create_group(request: StudyGroupRequest, current_user=Depends(get_current_user)):
    group_id = str(uuid.uuid4())[:8].upper()
    group = create_study_group(group_id, current_user.id, request.topic)
    return {"group_id": group_id, "topic": request.topic, "join_code": group_id}

@app.get("/group/join/{group_id}")
def join_group(group_id: str, current_user=Depends(get_current_user)):
    group = get_study_group(group_id)
    if not group:
        raise HTTPException(status_code=404, detail="Group not found!")
    if current_user.id not in group["members"]:
        group["members"].append(current_user.id)
        update_study_group(group_id, group)
    return {"group": group, "message": "Joined group!"}

# ─── STUDY GROUP WEBSOCKET ─────────────────
@app.websocket("/ws/group/{group_id}/{user_id}")
async def group_websocket(websocket: WebSocket, group_id: str, user_id: int):
    await manager.connect(websocket, group_id, user_id)

    await manager.send_to_room(group_id, {
        "type": "member_joined",
        "user_id": user_id,
        "members_count": manager.get_room_users(group_id)
    })

    try:
        while True:
            data = await websocket.receive_json()

            if data["type"] == "chat_message":
                group = get_study_group(group_id)
                if group:
                    message = {
                        "user_id": user_id,
                        "text": data.get("text", ""),
                        "timestamp": str(__import__('datetime').datetime.utcnow())
                    }
                    group["messages"].append(message)
                    if len(group["messages"]) > 100:
                        group["messages"] = group["messages"][-100:]
                    update_study_group(group_id, group)
                    await manager.send_to_room(group_id, {
                        "type": "new_message",
                        "message": message
                    })

            elif data["type"] == "update_notes":
                group = get_study_group(group_id)
                if group:
                    group["shared_notes"] = data.get("notes", "")
                    update_study_group(group_id, group)
                    await manager.send_to_room(group_id, {
                        "type": "notes_updated",
                        "notes": group["shared_notes"],
                        "updated_by": user_id
                    })

    except WebSocketDisconnect:
        manager.disconnect(websocket, group_id)
        await manager.send_to_room(group_id, {
            "type": "member_left",
            "user_id": user_id
        })

@app.post("/auth/signup")
def signup(request: SignupRequest, db: Session = Depends(get_db)):
    user = create_user(db, request.name, request.email, request.password)
    if not user:
        raise HTTPException(status_code=400, detail="Email already exists!")
    # Background mein welcome email bhejo
    send_welcome_email.delay(user.id, user.email, user.name)
    return {"message": "Account created!", "user": {"id": user.id, "name": user.name, "email": user.email}}

# Celery Status Check
@app.get("/celery-status")
def celery_status():
    try:
        inspect = celery_app.control.inspect()
        stats = inspect.stats()
        if stats:
            return {"status": "Celery Running! ✅"}
        return {"status": "Celery Workers Not Found ⚠️"}
    except:
        return {"status": "Celery Not Connected ❌"}
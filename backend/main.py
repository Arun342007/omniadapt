from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from backend.database import get_connection, init_db
from backend.models import AnswerIn
from fastapi import FastAPI, HTTPException

app = FastAPI(title="OmniAdapt")

# A temporary "database": a list of dictionaries.
# Later we'll replace this with a real database.
LESSONS = [
    {"id": 1, "title": "What is a Variable?", "difficulty": "easy",
     "content": "A variable stores a value with a name."},
    {"id": 2, "title": "Loops in Python", "difficulty": "medium",
     "content": "A loop repeats a block of code."},
    {"id": 3, "title": "Functions", "difficulty": "medium",
     "content": "A function is a reusable block of code."},
]

@app.get("/")
def home():
    return {"message": "Welcome to OmniAdapt"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/lessons")
def get_all_lessons():
    return LESSONS

@app.get("/lessons/{lesson_id}")
def get_lesson(lesson_id: int):
    for lesson in LESSONS:
        if lesson["id"] == lesson_id:
            return lesson
    raise HTTPException(status_code=404, detail="Lesson not found")

init_db()  # runs once when the server starts

@app.post("/answers", status_code=201)
def save_answer(answer: AnswerIn):
    with get_connection() as conn:
        cursor = conn.execute(
            """INSERT INTO answers
               (student_id, lesson_id, is_correct, time_taken_seconds)
               VALUES (?, ?, ?, ?)""",
            (answer.student_id, answer.lesson_id,
             int(answer.is_correct), answer.time_taken_seconds),
        )
    return {"message": "Answer saved", "id": cursor.lastrowid}

@app.get("/answers/{student_id}")
def get_student_answers(student_id: str):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM answers WHERE student_id = ?",
            (student_id,),
        ).fetchall()
    return [dict(row) for row in rows]

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

@app.get("/app")
def student_page():
    return FileResponse(FRONTEND_DIR / "index.html")
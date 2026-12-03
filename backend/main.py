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
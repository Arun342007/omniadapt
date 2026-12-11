import uuid
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_home_page_works():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "Welcome to OmniAdapt"


def test_get_all_lessons_returns_three():
    response = client.get("/lessons")
    assert response.status_code == 200
    assert len(response.json()) == 3


def test_get_one_lesson_by_id():
    response = client.get("/lessons/2")
    assert response.status_code == 200
    assert response.json()["title"] == "Loops in Python"


def test_missing_lesson_returns_404():
    response = client.get("/lessons/99")
    assert response.status_code == 404


def test_difficulty_filter_only_returns_matching_lessons():
    response = client.get("/lessons?difficulty=medium")
    lessons = response.json()
    assert len(lessons) == 2
    assert all(lesson["difficulty"] == "medium" for lesson in lessons)


def test_negative_time_is_rejected():
    bad_answer = {
        "student_id": "test_bad",
        "lesson_id": 1,
        "is_correct": True,
        "time_taken_seconds": -5,
    }
    response = client.post("/answers", json=bad_answer)
    assert response.status_code == 422


def test_new_student_has_zero_progress():
    student = f"test_{uuid.uuid4().hex[:8]}"  # a unique, random ID
    data = client.get(f"/progress/{student}").json()
    assert data["total_answers"] == 0
    assert data["accuracy_percent"] == 0.0


def test_accuracy_is_calculated_correctly():
    student = f"test_{uuid.uuid4().hex[:8]}"
    # Arrange: 2 correct and 2 wrong answers
    for is_correct in [True, True, False, False]:
        client.post("/answers", json={
            "student_id": student,
            "lesson_id": 1,
            "is_correct": is_correct,
            "time_taken_seconds": 5.0,
        })
    # Act
    data = client.get(f"/progress/{student}").json()
    # Assert
    assert data["total_answers"] == 4
    assert data["correct_answers"] == 2
    assert data["accuracy_percent"] == 50.0

def test_same_client_id_is_saved_only_once():
    student = f"test_{uuid.uuid4().hex[:8]}"
    answer = {
        "student_id": student,
        "lesson_id": 1,
        "is_correct": True,
        "time_taken_seconds": 3.0,
        "client_id": str(uuid.uuid4()),
    }
    first = client.post("/answers", json=answer).json()
    second = client.post("/answers", json=answer).json()
    assert first["message"] == "Answer saved"
    assert second["message"] == "Already saved"
    assert client.get(f"/progress/{student}").json()["total_answers"] == 1
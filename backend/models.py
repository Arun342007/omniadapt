from pydantic import BaseModel, Field

class AnswerIn(BaseModel):
    student_id: str = Field(min_length=1)
    lesson_id: int
    is_correct: bool
    time_taken_seconds: float = Field(ge=0)
    client_id: str | None = None  # optional, sent by the offline queue
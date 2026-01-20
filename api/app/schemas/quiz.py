from pydantic import BaseModel, Field


class QuizSubmitRequest(BaseModel):
    score: float = Field(ge=0, le=100, description="Quiz score between 0 and 100")


class QuizAttemptResponse(BaseModel):
    id: int
    user_id: int
    article_id: int
    score: float
    submitted_at: str
    
    class Config:
        from_attributes = True

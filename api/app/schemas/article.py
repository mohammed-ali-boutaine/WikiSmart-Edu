from pydantic import BaseModel, HttpUrl, Field
from typing import Literal, Optional, Dict, List
from datetime import datetime


class ArticleCreate(BaseModel):
    url: str
    title: str
    action: Optional[str] = None


class ArticleResponse(BaseModel):
    id: int
    user_id: int
    url: str
    title: str
    action: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


# action Schemas
class SummaryRequest(BaseModel):
    article_id: int
    content: str
    length: Literal["short", "medium"] = Field(default="medium", description="Summary length: short or medium")


class TranslationRequest(BaseModel):
    article_id: int
    content: str
    target_language: Literal["FR", "EN", "AR", "ES", "DE", "IT", "PT", "RU", "ZH", "JA"] = Field(
        description="Target language code"
    )


class QuizRequest(BaseModel):
    article_id: int
    content: str
    num_mcq: int = Field(default=5, ge=1, le=10, description="Number of multiple choice questions")
    num_open: int = Field(default=3, ge=1, le=5, description="Number of open-ended questions")


# response Schemas
class SummaryResponse(BaseModel):
    article_id: int
    action: str = "summary"
    length: str
    summary: str


class TranslationResponse(BaseModel):
    article_id: int
    action: str = "translation"
    target_language: str
    translated_text: str


class MCQOption(BaseModel):
    option: str
    is_correct: bool


class MCQuestion(BaseModel):
    question: str
    options: List[MCQOption]
    correct_answer: str


class OpenQuestion(BaseModel):
    question: str
    sample_answer: str


class QuizResponse(BaseModel):
    article_id: int
    action: str = "quiz"
    multiple_choice_questions: List[MCQuestion]
    open_questions: List[OpenQuestion]
    total_questions: int


class ProcessArticleRequest(BaseModel):
    url: str
    title: str
    content: str
    action: Literal["summary", "translation", "quiz"]

    summary_length: Optional[Literal["short", "medium"]] = "medium"
    target_language: Optional[Literal["FR", "EN", "AR", "ES", "DE", "IT", "PT", "RU", "ZH", "JA"]] = None
    num_mcq: Optional[int] = 5
    num_open: Optional[int] = 3

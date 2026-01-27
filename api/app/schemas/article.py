from pydantic import BaseModel, HttpUrl, Field
from typing import Literal, Optional, Dict, List
from datetime import datetime


class ArticleCreate(BaseModel):
    url: str = Field(..., min_length=1, max_length=2048, description="Valid article URL required")
    title: str = Field(..., min_length=1, max_length=500, description="Article title (1-500 characters)")
    action: Optional[str] = Field(None, description="Action to perform: summary, translation, or quiz")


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
    article_id: int = Field(..., gt=0, description="Valid article ID required")
    content: str = Field(..., min_length=10, description="Article content must be at least 10 characters")
    length: Literal["short", "medium"] = Field(default="medium", description="Summary length: 'short' (~100 words) or 'medium' (~250 words)")


class TranslationRequest(BaseModel):
    article_id: int = Field(..., gt=0, description="Valid article ID required")
    content: str = Field(..., min_length=1, description="Content to translate (must not be empty)")
    target_language: Literal["FR", "EN", "AR", "ES", "DE", "IT", "PT", "RU", "ZH", "JA"] = Field(
        ..., description="Target language: FR (French), EN (English), AR (Arabic), ES (Spanish), DE (German), IT (Italian), PT (Portuguese), RU (Russian), ZH (Chinese), JA (Japanese)"
    )


class QuizRequest(BaseModel):
    article_id: int = Field(..., gt=0, description="Valid article ID required")
    content: str = Field(..., min_length=50, description="Content must be at least 50 characters to generate meaningful questions")
    num_mcq: int = Field(default=5, ge=1, le=10, description="Number of multiple choice questions (1-10)")
    num_open: int = Field(default=3, ge=1, le=5, description="Number of open-ended questions (1-5)")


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
    url: str = Field(..., min_length=1, max_length=2048, description="Valid article URL")
    title: str = Field(..., min_length=1, max_length=500, description="Article title")
    content: str = Field(..., min_length=10, description="Article content (minimum 10 characters)")
    action: Literal["summary", "translation", "quiz"] = Field(..., description="Action type: 'summary', 'translation', or 'quiz'")

    summary_length: Optional[Literal["short", "medium"]] = Field(default="medium", description="Summary length for summary action")
    target_language: Optional[Literal["FR", "EN", "AR", "ES", "DE", "IT", "PT", "RU", "ZH", "JA"]] = Field(None, description="Target language for translation action")
    num_mcq: Optional[int] = Field(default=5, ge=1, le=10, description="Number of MCQs for quiz action (1-10)")
    num_open: Optional[int] = Field(default=3, ge=1, le=5, description="Number of open questions for quiz action (1-5)")

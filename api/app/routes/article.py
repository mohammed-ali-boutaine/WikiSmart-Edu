from fastapi import APIRouter, Depends, HTTPException, status, Body
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.security import get_current_user
from app.controllers.article_controller import article_controller
from app.schemas.article import (
    ArticleCreate,
    ArticleResponse,
    SummaryRequest,
    TranslationRequest,
    QuizRequest,
    SummaryResponse,
    TranslationResponse,
    QuizResponse,
    ProcessArticleRequest
)
from app.schemas.quiz import QuizSubmitRequest, QuizAttemptResponse
from app.models.user import User

article_router = APIRouter(prefix="/articles", tags=["Articles"])


@article_router.get("/", response_model=List[ArticleResponse])
async def get_user_articles(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all articles for the current user"""
    return await article_controller.get_user_articles(current_user, db)


@article_router.post("/", response_model=ArticleResponse, status_code=status.HTTP_201_CREATED)
async def create_article(
    article_data: ArticleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new article"""
    return await article_controller.create_article(article_data, current_user, db)


@article_router.get("/{article_id}", response_model=ArticleResponse)
async def get_article(
    article_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get article by ID"""
    return await article_controller.get_article(article_id, db)


@article_router.post("/process")
async def process_article(
    request: ProcessArticleRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Process an article with the specified action:
    - summary: Generate a summary (short or medium)
    - translation: Translate to target language
    - quiz: Generate quiz questions (MCQ and open-ended)
    """
    return await article_controller.process_article(request, current_user, db)


@article_router.post("/summary", response_model=SummaryResponse)
async def generate_summary(
    request: SummaryRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Generate a summary of article content
    
    - **article_id**: ID of the article
    - **content**: Text content to summarize
    - **length**: 'short' (3-5 sentences) or 'medium' (8-12 sentences)
    """
    return await article_controller.generate_summary(request)


@article_router.post("/translate", response_model=TranslationResponse)
async def translate_article(
    request: TranslationRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Translate article content to a target language
    
    - **article_id**: ID of the article
    - **content**: Text content to translate
    - **target_language**: Target language code (FR, EN, AR, ES, DE, IT, PT, RU, ZH, JA)
    """
    return await article_controller.translate_article(request)


@article_router.post("/quiz", response_model=QuizResponse)
async def generate_quiz(
    request: QuizRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Generate quiz questions from article content
    
    - **article_id**: ID of the article
    - **content**: Text content to generate quiz from
    - **num_mcq**: Number of multiple choice questions (1-10)
    - **num_open**: Number of open-ended questions (1-5)
    
    Returns:
    - Multiple choice questions with 4 options each (1 correct)
    - Open-ended questions with sample answers
    """
    return await article_controller.generate_quiz(request)


@article_router.post("/quiz/{article_id}/submit")
async def submit_quiz(
    article_id: int,
    quiz_data: QuizSubmitRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Submit a quiz attempt
    
    - **article_id**: ID of the article
    - **score**: Quiz score (0-100)
    """
    return await article_controller.submit_quiz(article_id, quiz_data.score, current_user, db)


@article_router.get("/quiz/my-attempts", response_model=List[QuizAttemptResponse])
async def get_my_quiz_attempts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all quiz attempts for the current user"""
    return await article_controller.get_user_attempts(current_user, db)

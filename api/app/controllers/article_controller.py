from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.article_service import ArticleService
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
from app.models.user import User


class ArticleController:
    def __init__(self):
        self.article_service = ArticleService()

    async def create_article(
        self,
        article_data: ArticleCreate,
        current_user: User,
        db: Session = Depends(get_db)
    ) -> ArticleResponse:
        article = self.article_service.create_article(db, article_data, current_user.id)
        return ArticleResponse.model_validate(article)

    async def get_article(
        self,
        article_id: int,
        db: Session = Depends(get_db)
    ) -> ArticleResponse:
        article = self.article_service.get_article_by_id(db, article_id)
        return ArticleResponse.model_validate(article)

    async def get_user_articles(
        self,
        current_user: User,
        db: Session = Depends(get_db)
    ) -> list[ArticleResponse]:
        """Get all articles for the current user"""
        articles = self.article_service.get_user_articles(db, current_user.id)
        return [ArticleResponse.model_validate(article) for article in articles]

    async def process_article(
        self,
        request: ProcessArticleRequest,
        current_user: User,
        db: Session = Depends(get_db)
    ):
        """Process article with specified action"""
        article_data = ArticleCreate(
            url=request.url,
            title=request.title,
            action=request.action
        )
        article = self.article_service.create_article(db, article_data, current_user.id)

        if request.action == "summary":
            summary_req = SummaryRequest(
                article_id=article.id,
                content=request.content,
                length=request.summary_length
            )
            return self.article_service.process_summary(summary_req)

        elif request.action == "translation":
            if not request.target_language:
                raise HTTPException(
                    status_code=400,
                    detail="target_language is required for translation action"
                )
            translation_req = TranslationRequest(
                article_id=article.id,
                content=request.content,
                target_language=request.target_language
            )
            return self.article_service.process_translation(translation_req)

        elif request.action == "quiz":
            quiz_req = QuizRequest(
                article_id=article.id,
                content=request.content,
                num_mcq=request.num_mcq,
                num_open=request.num_open
            )
            return self.article_service.process_quiz(quiz_req)

    async def generate_summary(
        self,
        request: SummaryRequest
    ) -> SummaryResponse:
        """Generate summary for article content"""
        return self.article_service.process_summary(request)

    async def translate_article(
        self,
        request: TranslationRequest
    ) -> TranslationResponse:
        return self.article_service.process_translation(request)

    async def generate_quiz(
        self,
        request: QuizRequest
    ) -> QuizResponse:
        return self.article_service.process_quiz(request)

    async def submit_quiz(
        self,
        article_id: int,
        score: float,
        current_user: User,
        db: Session = Depends(get_db)
    ):
       
        self.article_service.get_article_by_id(db, article_id)
        
        quiz_attempt = self.article_service.save_quiz_attempt(
            db=db,
            user_id=current_user.id,
            article_id=article_id,
            score=score
        )
        
        return {
            "message": "Quiz submitted successfully",
            "attempt_id": quiz_attempt.id,
            "score": quiz_attempt.score,
            "submitted_at": quiz_attempt.submitted_at
        }

    async def get_user_attempts(
        self,
        current_user: User,
        db: Session = Depends(get_db)
    ):
        attempts = self.article_service.get_user_quiz_attempts(db, current_user.id)
        return attempts


article_controller = ArticleController()

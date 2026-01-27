from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.article import Article
from app.models.quiz_attempt import QuizAttempt
from app.schemas.article import (
    ArticleCreate,
    SummaryRequest,
    TranslationRequest,
    QuizRequest,
    SummaryResponse,
    TranslationResponse,
    QuizResponse
)
from app.services.ai_service import AiService



class ArticleService:
    def __init__(self):
        self.ai_service = AiService()

    def create_article(self, db: Session, article_data: ArticleCreate, user_id: int) -> Article:
        """Create a new article in the database"""
        db_article = Article(
            user_id=user_id,
            url=article_data.url,
            title=article_data.title,
            action=article_data.action
        )
        db.add(db_article)
        db.commit()
        db.refresh(db_article)
        return db_article

    def get_article_by_id(self, db: Session, article_id: int) -> Article:
        """Get article by ID"""
        article = db.query(Article).filter(Article.id == article_id).first()
        if not article:
            raise HTTPException(status_code=404, detail="Article not found")
        return article

    def get_user_articles(self, db: Session, user_id: int) -> list[Article]:
        """Get all articles for a specific user"""
        articles = db.query(Article).filter(Article.user_id == user_id).order_by(Article.created_at.desc()).all()
        return articles

    def process_summary(self, request: SummaryRequest) -> SummaryResponse:
        """Process summary request"""
        summary = self.ai_service.generate_summary(
            content=request.content,
            length=request.length
        )
        
        return SummaryResponse(
            article_id=request.article_id,
            length=request.length,
            summary=summary
        )

    def process_translation(self, request: TranslationRequest) -> TranslationResponse:
        """Process translation request"""
        translated_text = self.ai_service.translate_text(
            content=request.content,
            target_language=request.target_language
        )
        
        return TranslationResponse(
            article_id=request.article_id,
            target_language=request.target_language,
            translated_text=translated_text
        )

    def process_quiz(self, request: QuizRequest) -> QuizResponse:
        """Process quiz generation request"""
        quiz_data = self.ai_service.generate_quiz(
            content=request.content,
            num_mcq=request.num_mcq,
            num_open=request.num_open
        )
        
        return QuizResponse(
            article_id=request.article_id,
            multiple_choice_questions=quiz_data["multiple_choice_questions"],
            open_questions=quiz_data["open_questions"],
            total_questions=len(quiz_data["multiple_choice_questions"]) + len(quiz_data["open_questions"])
        )

    def save_quiz_attempt(
        self,
        db: Session,
        user_id: int,
        article_id: int,
        score: float
    ) -> QuizAttempt:
        """Save a quiz attempt to the database"""
        quiz_attempt = QuizAttempt(
            user_id=user_id,
            article_id=article_id,
            score=score
        )
        db.add(quiz_attempt)
        db.commit()
        db.refresh(quiz_attempt)
        return quiz_attempt

    def get_user_quiz_attempts(self, db: Session, user_id: int):
        """Get all quiz attempts for a user"""
        return db.query(QuizAttempt).filter(QuizAttempt.user_id == user_id).all()

    def get_article_quiz_attempts(self, db: Session, article_id: int):
        """Get all quiz attempts for an article"""
        return db.query(QuizAttempt).filter(QuizAttempt.article_id == article_id).all()

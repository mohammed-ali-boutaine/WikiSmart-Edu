from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import engine, Base
from app.routes.auth import auth_router
from app.routes.article import article_router
from app.routes.ingest import router as ingest_router

# create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="WikiSmart-Edu API")

# cors
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# routes
app.include_router(auth_router)
app.include_router(article_router)
app.include_router(ingest_router, prefix="/ingest", tags=["Ingest"])


@app.get("/")
async def root():
    return {"message": "WikiSmart-Edu API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
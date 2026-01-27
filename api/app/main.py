from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.core.database import engine, Base
from app.routes.auth import auth_router
from app.routes.article import article_router
from app.routes.ingest import router as ingest_router

# create database tables
# Base.metadata.drop_all(bind=engine)  # Drops all tables
Base.metadata.create_all(bind=engine)  

app = FastAPI(title="WikiSmart-Edu API")

# Custom validation error handler
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for error in exc.errors():
        # Extract field name properly, excluding 'body' from location
        loc = error["loc"]
        # Filter out 'body' and convert all parts to string
        field_parts = []
        for item in loc:
            if item != "body":
                field_parts.append(str(item))
        
        # Join field parts
        if not field_parts:
            # If no field parts, check if it's a body-level error
            if len(loc) == 1 and loc[0] == "body":
                field = "body"
                msg = "Request body is required. Please send valid JSON data."
            else:
                field = "request"
                msg = error.get("msg", "Invalid request")
        else:
            field = ".".join(field_parts)
            msg = error.get("msg", "Invalid value")
        
        errors.append({
            "field": field,
            "message": msg,
            "type": error.get("type", "error")
        })
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": "Validation error", "errors": errors}
    )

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
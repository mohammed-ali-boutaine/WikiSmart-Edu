from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.user import User
from app.core.security import hash_password, verify_password, create_access_token
import re

def register_user(db: Session, username: str, email: str, password: str):
    # Sanitize inputs
    username = username.strip()
    email = email.strip().lower()
    
    # Additional SQL injection pattern check
    sql_patterns = ["--", ";", "/*", "*/", "xp_", "sp_", "DROP", "DELETE", "INSERT", "UPDATE"]
    for pattern in sql_patterns:
        if pattern in username.upper():
            raise HTTPException(status_code=400, detail="Invalid characters in username")
    
    # Check if username already exists (case-insensitive)
    existing_user = db.query(User).filter(
        User.username.ilike(username)
    ).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    # Check if email already exists (case-insensitive)
    existing_email = db.query(User).filter(
        User.email.ilike(email)
    ).first()
    if existing_email:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Check for similar usernames (prevent typosquatting)
    similar_users = db.query(User).filter(
        User.username.ilike(f"%{username[:4]}%")
    ).limit(10).all()
    
    if len(similar_users) > 5:
        raise HTTPException(
            status_code=400, 
            detail="Too many similar usernames exist. Please choose a more unique username."
        )
    
    user = User(
        username=username,
        email=email,
        hashed_password=hash_password(password)
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token({"sub": str(user.id)})
    return token

def authenticate_user(db: Session, username: str, password: str):
    # Sanitize input
    username = username.strip()
    
    # Check user exists and is active (case-insensitive)
    user = db.query(User).filter(User.username.ilike(username)).first()
    if not user:
        return None
    
    # Check if account is active
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is deactivated")
    
    # Verify password
    if not verify_password(password, user.hashed_password):
        return None
    
    return user

def login_user(db: Session, username: str, password: str):
    user = authenticate_user(db, username, password)
    if not user:
        return None
    token = create_access_token({"sub": str(user.id)})
    return token

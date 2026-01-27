from enum import Enum
from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional
import re


# role enum
class Role(str, Enum):
    USER = "user"
    ADMIN = "admin"


# Blocked usernames
BLOCKED_USERNAMES = {
    "admin", "root", "administrator", "system", "moderator",
    "test", "guest", "null", "undefined", "api", "support"
}


class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="Username must be 3-50 characters", pattern="^[a-zA-Z0-9_-]+$")
    email: EmailStr = Field(..., description="Valid email address required")
    role: Role = Field(default=Role.USER, description="User role: user or admin")
    
    @field_validator('username')
    @classmethod
    def validate_username(cls, v: str) -> str:
        # Trim whitespace
        v = v.strip()
        
        # Check if username is blocked
        if v.lower() in BLOCKED_USERNAMES:
            raise ValueError(f"Username '{v}' is not allowed")
        
        # Must start with a letter
        if not v[0].isalpha():
            raise ValueError("Username must start with a letter")
        
        # Cannot be only numbers
        if v.replace('_', '').replace('-', '').isdigit():
            raise ValueError("Username cannot be only numbers")
        
        # No consecutive special characters
        if '__' in v or '--' in v or '_-' in v or '-_' in v:
            raise ValueError("Username cannot contain consecutive special characters")
        
        return v
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v: str) -> str:
        # Trim whitespace and convert to lowercase
        v = v.strip().lower()
        return v

class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=100, description="Password must be at least 6 characters")
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        # No whitespace allowed
        if ' ' in v:
            raise ValueError("Password cannot contain spaces")
        
        return v

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50, description="Username must be 3-50 characters", pattern="^[a-zA-Z0-9_-]+$")
    email: Optional[EmailStr] = Field(None, description="Valid email address")
    password: Optional[str] = Field(None, min_length=6, max_length=100, description="Password must be at least 6 characters")
    role: Optional[Role] = Field(None, description="User role: user or admin")
    is_active: Optional[bool] = Field(None, description="Account active status")

class UserResponse(UserBase):
    id: int
    is_active: bool

    class Config:
        from_attributes = True





class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[Role] = None

class LoginRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="Username required")
    password: str = Field(..., min_length=1, max_length=100, description="Password required")
    
    @field_validator('username', 'password')
    @classmethod
    def trim_fields(cls, v: str) -> str:
        return v.strip()
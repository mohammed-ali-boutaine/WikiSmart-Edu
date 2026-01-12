from enum import Enum
from pydantic import BaseModel , EmailStr
from typing import Optional


# role enum
class Role(str, Enum):
    USER = "user"
    ADMIN = "admin"




class UserBase(BaseModel):
    username : str 
    email : EmailStr
    role : Role = Role.USER

class UserCreate(UserBase):
    password : str

class UserUpdate(UserBase):
    email : Optional[EmailStr] = None
    password : Optional[str] = None
    role : Optional[Role] = None
    is_actove : Optional[bool] = None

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
    username : str
    password : str
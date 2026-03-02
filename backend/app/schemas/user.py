from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from app.models.user import UserRole


class UserBase(BaseModel):
    email: EmailStr
    first_name: str
    last_name: str
    role: UserRole = UserRole.STAFF


class UserCreate(UserBase):
    password: str


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    last_login: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse


class LawyerBase(BaseModel):
    bar_number: str
    specialization: str
    hourly_rate: int
    years_experience: int = 0
    bio: Optional[str] = None


class LawyerCreate(LawyerBase):
    user_id: int


class LawyerResponse(LawyerBase):
    id: int
    user_id: int
    cases_active_count: int
    cases_total_count: int
    win_rate: int
    user: Optional[UserResponse] = None
    
    class Config:
        from_attributes = True

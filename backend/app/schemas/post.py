from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.schemas.user import UserResponse


class PostBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)
    emotion_type: str = Field(..., min_length=1, max_length=20)
    is_public: bool = True


class PostCreate(PostBase):
    pass


class PostUpdate(BaseModel):
    content: Optional[str] = Field(None, min_length=1, max_length=2000)
    emotion_type: Optional[str] = Field(None, min_length=1, max_length=20)
    is_public: Optional[bool] = None


class PostResponse(PostBase):
    id: int
    author_id: int
    created_at: str
    updated_at: Optional[str] = None

    class Config:
        from_attributes = True


class PostWithAuthor(PostResponse):
    author: UserResponse

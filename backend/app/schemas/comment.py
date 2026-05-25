from pydantic import BaseModel, Field
from typing import Optional
from app.schemas.user import UserResponse


class CommentBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=1000)


class CommentCreate(CommentBase):
    post_id: int


class CommentUpdate(BaseModel):
    content: Optional[str] = Field(None, min_length=1, max_length=1000)


class CommentResponse(CommentBase):
    id: int
    post_id: int
    author_id: int
    created_at: str
    updated_at: Optional[str] = None

    class Config:
        from_attributes = True


class CommentWithAuthor(CommentResponse):
    author: UserResponse

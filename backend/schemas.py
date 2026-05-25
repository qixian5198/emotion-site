from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List, Any

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: Optional[str] = None

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    password: Optional[str] = Field(None, min_length=6)

class UserResponse(UserBase):
    id: int
    is_active: bool
    is_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True

class UserInDB(UserResponse):
    hashed_password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# Pagination schemas
class PaginationParams(BaseModel):
    page: int = Field(1, ge=1)
    size: int = Field(20, ge=1, le=100)

class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    size: int
    pages: int

# Post schemas
class PostBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)
    emotion_type: str = Field(..., min_length=1, max_length=20)
    is_private: bool = False

class PostCreate(PostBase):
    pass

class PostUpdate(BaseModel):
    content: Optional[str] = Field(None, min_length=1, max_length=2000)
    emotion_type: Optional[str] = Field(None, min_length=1, max_length=20)
    is_private: Optional[bool] = None

class PostResponse(PostBase):
    id: int
    user_id: int
    author: UserResponse
    comment_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Comment schemas
class CommentBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=1000)

class CommentCreate(CommentBase):
    post_id: int
    parent_id: Optional[int] = None

class CommentUpdate(BaseModel):
    content: Optional[str] = Field(None, min_length=1, max_length=1000)

class CommentResponse(CommentBase):
    id: int
    user_id: int
    post_id: int
    parent_id: Optional[int]
    author: UserResponse
    reply_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Private Message schemas
class PrivateMessageBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)
    receiver_id: int

class PrivateMessageCreate(PrivateMessageBase):
    pass

class PrivateMessageResponse(PrivateMessageBase):
    id: int
    sender_id: int
    is_read: bool
    created_at: datetime
    sender: UserResponse
    receiver: UserResponse

    class Config:
        from_attributes = True

class MessageUpdate(BaseModel):
    is_read: Optional[bool] = None


# Aliases for backward compatibility with routers that use "Message*"
MessageCreate = PrivateMessageCreate
MessageResponse = PrivateMessageResponse

from pydantic import BaseModel, Field
from typing import Optional
from app.schemas.user import UserResponse


class MessageBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)
    receiver_id: int


class MessageCreate(MessageBase):
    pass


class MessageResponse(BaseModel):
    id: int
    content: str
    sender_id: int
    receiver_id: int
    is_read: bool
    created_at: str

    class Config:
        from_attributes = True


class MessageWithSender(MessageResponse):
    sender: UserResponse

from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional, List, Dict, Any
from models import User, Post, Comment, PrivateMessage
from schemas import UserCreate, UserUpdate, PostCreate, PostUpdate, CommentCreate, CommentUpdate, PrivateMessageCreate
from auth import get_password_hash, verify_password


# User CRUD
def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    return db.query(User).filter(User.username == username).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.query(User).filter(User.email == email).first()


def create_user(db: Session, user: UserCreate) -> User:
    hashed_password = get_password_hash(user.password)
    db_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password,
        full_name=user.full_name,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    user = get_user_by_username(db, username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def update_user(db: Session, user_id: int, user_update: UserUpdate) -> Optional[User]:
    db_user = get_user_by_id(db, user_id)
    if not db_user:
        return None
    update_data = user_update.model_dump(exclude_unset=True)
    if "password" in update_data:
        update_data["hashed_password"] = get_password_hash(update_data.pop("password"))
    for field, value in update_data.items():
        setattr(db_user, field, value)
    db_user.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_user)
    return db_user


def deactivate_user(db: Session, user_id: int) -> bool:
    db_user = get_user_by_id(db, user_id)
    if not db_user:
        return False
    db_user.is_active = False
    db.commit()
    return True


# Post CRUD
def get_post(db: Session, post_id: int) -> Optional[Post]:
    return db.query(Post).filter(Post.id == post_id).first()


def get_posts(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    author_id: Optional[int] = None,
    is_private: Optional[bool] = None
) -> List[Post]:
    query = db.query(Post)
    if author_id is not None:
        query = query.filter(Post.author_id == author_id)
    if is_private is not None:
        query = query.filter(Post.is_private == is_private)
    return query.offset(skip).limit(limit).all()


def create_post(db: Session, post: PostCreate, author_id: int) -> Post:
    db_post = Post(
        content=post.content,
        emotion_type=post.emotion_type,
        is_private=post.is_private,
        author_id=author_id,
    )
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post


def update_post(db: Session, post_id: int, post_update: PostUpdate, user_id: int) -> Optional[Post]:
    db_post = get_post(db, post_id)
    if not db_post or db_post.author_id != user_id:
        return None
    update_data = post_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_post, field, value)
    db_post.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_post)
    return db_post


def delete_post(db: Session, post_id: int, user_id: int) -> bool:
    db_post = get_post(db, post_id)
    if not db_post or db_post.author_id != user_id:
        return False
    db.delete(db_post)
    db.commit()
    return True


# Comment CRUD
def get_comment(db: Session, comment_id: int) -> Optional[Comment]:
    return db.query(Comment).filter(Comment.id == comment_id).first()


def get_comments_by_post(db: Session, post_id: int, skip: int = 0, limit: int = 100) -> List[Comment]:
    return db.query(Comment).filter(Comment.post_id == post_id).offset(skip).limit(limit).all()


def create_comment(db: Session, comment: CommentCreate, author_id: int) -> Comment:
    db_comment = Comment(
        content=comment.content,
        author_id=author_id,
        post_id=comment.post_id,
    )
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    return db_comment


def update_comment(db: Session, comment_id: int, comment_update: CommentUpdate, user_id: int) -> Optional[Comment]:
    db_comment = get_comment(db, comment_id)
    if not db_comment or db_comment.author_id != user_id:
        return None
    update_data = comment_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_comment, field, value)
    db_comment.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_comment)
    return db_comment


def delete_comment(db: Session, comment_id: int, user_id: int) -> bool:
    db_comment = get_comment(db, comment_id)
    if not db_comment or db_comment.author_id != user_id:
        return False
    db.delete(db_comment)
    db.commit()
    return True


# Private Message CRUD
def get_message(db: Session, message_id: int) -> Optional[PrivateMessage]:
    return db.query(PrivateMessage).filter(PrivateMessage.id == message_id).first()


def get_messages(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    sender_id: Optional[int] = None,
    receiver_id: Optional[int] = None,
    is_read: Optional[bool] = None
) -> List[PrivateMessage]:
    query = db.query(PrivateMessage)
    if sender_id is not None:
        query = query.filter(PrivateMessage.sender_id == sender_id)
    if receiver_id is not None:
        query = query.filter(PrivateMessage.receiver_id == receiver_id)
    if is_read is not None:
        query = query.filter(PrivateMessage.is_read == is_read)
    return query.order_by(PrivateMessage.created_at.desc()).offset(skip).limit(limit).all()


def create_message(db: Session, message: PrivateMessageCreate, sender_id: int) -> PrivateMessage:
    db_message = PrivateMessage(
        content=message.content,
        sender_id=sender_id,
        receiver_id=message.receiver_id,
    )
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    return db_message


def mark_message_as_read(db: Session, message_id: int, user_id: int) -> Optional[PrivateMessage]:
    db_message = get_message(db, message_id)
    if not db_message or db_message.receiver_id != user_id:
        return None
    db_message.is_read = True
    db.commit()
    db.refresh(db_message)
    return db_message


def get_unread_message_count(db: Session, user_id: int) -> int:
    return db.query(PrivateMessage).filter(
        PrivateMessage.receiver_id == user_id,
        PrivateMessage.is_read == False
    ).count()

"""Message service layer: business logic for private messages."""
from sqlalchemy.orm import Session
from app.models import Message, User
from app.schemas.message import MessageCreate


def send_message(db: Session, message_create: MessageCreate, sender_id: int) -> Message | None:
    """Send a private message to another user."""
    # Verify receiver exists
    receiver = db.query(User).filter(User.id == message_create.receiver_id).first()
    if not receiver:
        return None
    if sender_id == receiver.id:
        return None  # Cannot send to self
    message = Message(
        content=message_create.content,
        sender_id=sender_id,
        receiver_id=message_create.receiver_id,
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    return message


def get_message(db: Session, message_id: int) -> Message | None:
    """Fetch a message by ID."""
    return db.query(Message).filter(Message.id == message_id).first()


def get_inbox(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 20,
    unread_only: bool = False,
) -> list[Message]:
    """Get received messages for a user."""
    query = db.query(Message).filter(Message.receiver_id == user_id)
    if unread_only:
        query = query.filter(Message.is_read == False)
    return query.order_by(Message.created_at.desc()).offset(skip).limit(limit).all()


def get_sent(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 20,
) -> list[Message]:
    """Get sent messages for a user."""
    return (
        db.query(Message)
        .filter(Message.sender_id == user_id)
        .order_by(Message.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def mark_as_read(db: Session, message: Message) -> Message:
    """Mark a message as read."""
    if not message.is_read:
        message.is_read = True
        db.commit()
        db.refresh(message)
    return message

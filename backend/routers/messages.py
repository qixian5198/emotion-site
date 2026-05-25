"""Private message endpoints: send, inbox, sent, mark as read."""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database import get_db
from models import User, PrivateMessage as MessageModel
from schemas import MessageCreate, PrivateMessageResponse, MessageResponse, MessageUpdate, UserResponse, PaginationParams, PaginatedResponse
from auth import get_current_user

router = APIRouter(prefix="/messages", tags=["messages"])


async def get_message_or_404(message_id: int, db: AsyncSession) -> MessageModel:
    """Fetch a message or raise 404."""
    stmt = select(MessageModel).where(MessageModel.id == message_id)
    result = await db.execute(stmt)
    message = result.scalar_one_or_none()
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    return message


@router.post("", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def send_message(
    message_data: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Send a private message to another user."""
    # Verify receiver exists
    stmt = select(User).where(User.id == message_data.receiver_id)
    result = await db.execute(stmt)
    receiver = result.scalar_one_or_none()
    if not receiver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Receiver not found"
        )

    if current_user.id == receiver.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot send message to yourself"
        )

    # Create message
    new_message = MessageModel(
        sender_id=current_user.id,
        receiver_id=message_data.receiver_id,
        content=message_data.content,
    )
    db.add(new_message)
    await db.commit()
    await db.refresh(new_message)

    # Build response with sender and receiver details
    response = MessageResponse(
        id=new_message.id,
        sender_id=new_message.sender_id,
        receiver_id=new_message.receiver_id,
        content=new_message.content,
        is_read=new_message.is_read,
        created_at=new_message.created_at,
        sender=UserResponse(
            id=current_user.id,
            email=current_user.email,
            username=current_user.username,
            is_active=current_user.is_active,
            created_at=current_user.created_at,
        ),
        receiver=UserResponse(
            id=receiver.id,
            email=receiver.email,
            username=receiver.username,
            is_active=receiver.is_active,
            created_at=receiver.created_at,
        ),
    )
    return response


@router.get("/inbox", response_model=PaginatedResponse)
async def get_inbox(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Items per page"),
    unread_only: bool = Query(False, description="Only unread messages"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get received messages (inbox) with pagination."""
    stmt = select(MessageModel).where(MessageModel.receiver_id == current_user.id)
    if unread_only:
        stmt = stmt.where(MessageModel.is_read == False)

    # Count total
    count_stmt = select(func.count()).select_from(stmt.subquery())
    result = await db.execute(count_stmt)
    total = result.scalar()

    # Pagination
    offset = (page - 1) * size
    stmt = stmt.order_by(desc(MessageModel.created_at)).offset(offset).limit(size)
    result = await db.execute(stmt)
    messages = result.scalars().unique().all()

    # Build response items with sender info
    items = []
    for msg in messages:
        # Fetch sender info
        sender_stmt = select(User).where(User.id == msg.sender_id)
        sender_result = await db.execute(sender_stmt)
        sender = sender_result.scalar_one()

        items.append(MessageResponse(
            id=msg.id,
            sender_id=msg.sender_id,
            receiver_id=msg.receiver_id,
            content=msg.content,
            is_read=msg.is_read,
            created_at=msg.created_at,
            sender=UserResponse(
                id=sender.id,
                email=sender.email,
                username=sender.username,
                is_active=sender.is_active,
                created_at=sender.created_at,
            ),
            receiver=UserResponse(
                id=current_user.id,
                email=current_user.email,
                username=current_user.username,
                is_active=current_user.is_active,
                created_at=current_user.created_at,
            ),
        ))

    pages = (total + size - 1) // size if total > 0 else 0
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        size=size,
        pages=pages,
    )


@router.get("/sent", response_model=PaginatedResponse)
async def get_sent_messages(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Items per page"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get sent messages with pagination."""
    stmt = select(MessageModel).where(MessageModel.sender_id == current_user.id)

    # Count total
    count_stmt = select(func.count()).select_from(stmt.subquery())
    result = await db.execute(count_stmt)
    total = result.scalar()

    offset = (page - 1) * size
    stmt = stmt.order_by(desc(MessageModel.created_at)).offset(offset).limit(size)
    result = await db.execute(stmt)
    messages = result.scalars().unique().all()

    items = []
    for msg in messages:
        # Fetch receiver info
        receiver_stmt = select(User).where(User.id == msg.receiver_id)
        receiver_result = await db.execute(receiver_stmt)
        receiver = receiver_result.scalar_one()

        items.append(MessageResponse(
            id=msg.id,
            sender_id=msg.sender_id,
            receiver_id=msg.receiver_id,
            content=msg.content,
            is_read=msg.is_read,
            created_at=msg.created_at,
            sender=UserResponse(
                id=current_user.id,
                email=current_user.email,
                username=current_user.username,
                is_active=current_user.is_active,
                created_at=current_user.created_at,
            ),
            receiver=UserResponse(
                id=receiver.id,
                email=receiver.email,
                username=receiver.username,
                is_active=receiver.is_active,
                created_at=receiver.created_at,
            ),
        ))

    pages = (total + size - 1) // size if total > 0 else 0
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        size=size,
        pages=pages,
    )


@router.get("/{message_id}", response_model=MessageResponse)
async def get_message(
    message_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific message. User must be sender or receiver."""
    message = await get_message_or_404(message_id, db)

    if message.sender_id != current_user.id and message.receiver_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this message"
        )

    # Load sender and receiver details
    sender_stmt = select(User).where(User.id == message.sender_id)
    receiver_stmt = select(User).where(User.id == message.receiver_id)
    sender_result = await db.execute(sender_stmt)
    receiver_result = await db.execute(receiver_stmt)
    sender = sender_result.scalar_one()
    receiver = receiver_result.scalar_one()

    # If current user is the receiver, mark as read
    if message.receiver_id == current_user.id and not message.is_read:
        message.is_read = True
        await db.commit()
        await db.refresh(message)

    return MessageResponse(
        id=message.id,
        sender_id=message.sender_id,
        receiver_id=message.receiver_id,
        content=message.content,
        is_read=message.is_read,
        created_at=message.created_at,
        sender=UserResponse(
            id=sender.id,
            email=sender.email,
            username=sender.username,
            is_active=sender.is_active,
            created_at=sender.created_at,
        ),
        receiver=UserResponse(
            id=receiver.id,
            email=receiver.email,
            username=receiver.username,
            is_active=receiver.is_active,
            created_at=receiver.created_at,
        ),
    )


@router.post("/{message_id}/read", response_model=MessageResponse)
async def mark_as_read(
    message_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Mark a message as read. Only the receiver can mark as read."""
    message = await get_message_or_404(message_id, db)

    if message.receiver_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the receiver can mark message as read"
        )

    if not message.is_read:
        message.is_read = True
        await db.commit()
        await db.refresh(message)

    # Return full message with sender/receiver details
    sender_stmt = select(User).where(User.id == message.sender_id)
    receiver_stmt = select(User).where(User.id == message.receiver_id)
    sender_result = await db.execute(sender_stmt)
    receiver_result = await db.execute(receiver_stmt)
    sender = sender_result.scalar_one()
    receiver = receiver_result.scalar_one()

    return MessageResponse(
        id=message.id,
        sender_id=message.sender_id,
        receiver_id=message.receiver_id,
        content=message.content,
        is_read=message.is_read,
        created_at=message.created_at,
        sender=UserResponse(
            id=sender.id,
            email=sender.email,
            username=sender.username,
            is_active=sender.is_active,
            created_at=sender.created_at,
        ),
        receiver=UserResponse(
            id=receiver.id,
            email=receiver.email,
            username=receiver.username,
            is_active=receiver.is_active,
            created_at=receiver.created_at,
        ),
    )

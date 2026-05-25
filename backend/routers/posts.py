"""Post endpoints: CRUD operations for emotion posts."""
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from typing import Optional

from database import get_db
from models import User, Post, Comment
from schemas import (
    PostCreate, PostUpdate, PostResponse, UserResponse,
    PaginationParams, PaginatedResponse
)
from auth import get_current_user, get_optional_current_user

router = APIRouter(prefix="/posts", tags=["posts"])

@router.get("", response_model=PaginatedResponse)
async def list_posts(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Items per page"),
    emotion_type: str = Query(None, description="Filter by emotion type"),
    user_id: int = Query(None, description="Filter by user ID"),
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List posts with pagination and optional filters."""
    # Build query
    stmt = select(Post).options(selectinload(Post.author))

    # Privacy filter: private posts only visible to the author
    if current_user is None:
        stmt = stmt.where(Post.is_private == False)
    else:
        stmt = stmt.where((Post.is_private == False) | (Post.user_id == current_user.id))

    # Apply filters
    if emotion_type:
        stmt = stmt.where(Post.emotion_type == emotion_type.lower())
    if user_id:
        stmt = stmt.where(Post.user_id == user_id)

    # Count total
    count_stmt = select(func.count()).select_from(stmt.subquery())
    result = await db.execute(count_stmt)
    total = result.scalar()

    # Calculate offset
    offset = (page - 1) * size

    # Fetch posts with author eager-loaded
    stmt = stmt.order_by(desc(Post.created_at)).offset(offset).limit(size)
    result = await db.execute(stmt)
    posts = result.scalars().unique().all()

    # Build response items with comment counts
    items = []
    for post in posts:
        # Count comments
        comment_count_stmt = select(func.count(Comment.id)).where(Comment.post_id == post.id)
        comment_count = await db.scalar(comment_count_stmt) or 0

        post_response = PostResponse(
            id=post.id,
            user_id=post.user_id,
            content=post.content,
            emotion_type=post.emotion_type,
            author=UserResponse(
                id=post.author.id,
                email=post.author.email,
                username=post.author.username,
                is_active=post.author.is_active,
                created_at=post.author.created_at,
            ),
            created_at=post.created_at,
            updated_at=post.updated_at,
            comment_count=comment_count,
        )
        items.append(post_response)

    # Pagination metadata
    pages = (total + size - 1) // size if total > 0 else 0

    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        size=size,
        pages=pages,
    )

@router.get("/{post_id}", response_model=PostResponse)
async def get_post(
    post_id: int,
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a single post by ID with author and comment count."""
    stmt = select(Post).options(selectinload(Post.author)).where(Post.id == post_id)
    result = await db.execute(stmt)
    post = result.scalar_one_or_none()

    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )

    # Privacy check: private posts only visible to the author
    if post.is_private and (current_user is None or current_user.id != post.user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )

    # Count comments
    comment_count_stmt = select(func.count(Comment.id)).where(Comment.post_id == post.id)
    comment_count = await db.scalar(comment_count_stmt) or 0

    return PostResponse(
        id=post.id,
        user_id=post.user_id,
        content=post.content,
        emotion_type=post.emotion_type,
        author=UserResponse(
            id=post.author.id,
            email=post.author.email,
            username=post.author.username,
            is_active=post.author.is_active,
            created_at=post.author.created_at,
        ),
        created_at=post.created_at,
        updated_at=post.updated_at,
        comment_count=comment_count,
    )

@router.post("", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
async def create_post(
    post_data: PostCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new post (authenticated)."""
    new_post = Post(
        user_id=current_user.id,
        content=post_data.content,
        emotion_type=post_data.emotion_type.lower(),
        is_private=post_data.is_private,
    )
    db.add(new_post)
    await db.commit()
    await db.refresh(new_post)

    # Build response with author info
    response = PostResponse(
        id=new_post.id,
        user_id=new_post.user_id,
        content=new_post.content,
        emotion_type=new_post.emotion_type,
        author=UserResponse(
            id=current_user.id,
            email=current_user.email,
            username=current_user.username,
            is_active=current_user.is_active,
            created_at=current_user.created_at,
        ),
        created_at=new_post.created_at,
        updated_at=new_post.updated_at,
        comment_count=0,
    )
    return response

@router.put("/{post_id}", response_model=PostResponse)
async def update_post(
    post_id: int,
    post_update: PostUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a post (owner only)."""
    stmt = select(Post).where(Post.id == post_id)
    result = await db.execute(stmt)
    post = result.scalar_one_or_none()

    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )

    if post.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only edit your own posts"
        )

    # Update allowed fields
    if post_update.content is not None:
        post.content = post_update.content
    if post_update.emotion_type is not None:
        post.emotion_type = post_update.emotion_type.lower()
    if post_update.is_private is not None:
        post.is_private = post_update.is_private

    await db.commit()
    await db.refresh(post)

    # Count comments for response
    comment_count_stmt = select(func.count(Comment.id)).where(Comment.post_id == post.id)
    comment_count = await db.scalar(comment_count_stmt) or 0

    return PostResponse(
        id=post.id,
        user_id=post.user_id,
        content=post.content,
        emotion_type=post.emotion_type,
        author=UserResponse(
            id=post.author.id,
            email=post.author.email,
            username=post.author.username,
            is_active=post.author.is_active,
            created_at=post.author.created_at,
        ),
        created_at=post.created_at,
        updated_at=post.updated_at,
        comment_count=comment_count,
    )

@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a post (owner only)."""
    stmt = select(Post).where(Post.id == post_id)
    result = await db.execute(stmt)
    post = result.scalar_one_or_none()

    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )

    if post.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own posts"
        )

    await db.delete(post)
    await db.commit()
    return None

"""Comment endpoints: CRUD with nested replies."""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database import get_db
from models import User, Comment as CommentModel, Post as PostModel
from schemas import CommentCreate, CommentUpdate, CommentResponse, UserResponse, PaginationParams, PaginatedResponse
from auth import get_current_user

router = APIRouter(prefix="/comments", tags=["comments"])


@router.get("", response_model=PaginatedResponse)
async def list_comments(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Items per page"),
    post_id: int = Query(None, description="Filter by post ID"),
    user_id: int = Query(None, description="Filter by user ID"),
    db: AsyncSession = Depends(get_db),
):
    """List comments with pagination and optional filters."""
    stmt = select(CommentModel).options(
        selectinload(CommentModel.author),
        selectinload(CommentModel.post),
        selectinload(CommentModel.replies).selectinload(CommentModel.author)
    )

    # Apply filters
    if post_id:
        stmt = stmt.where(CommentModel.post_id == post_id)
    if user_id:
        stmt = stmt.where(CommentModel.user_id == user_id)

    # Count total
    count_stmt = select(func.count()).select_from(stmt.subquery())
    result = await db.execute(count_stmt)
    total = result.scalar()

    offset = (page - 1) * size

    # Fetch comments ordered by created_at descending
    stmt = stmt.order_by(desc(CommentModel.created_at)).offset(offset).limit(size)
    result = await db.execute(stmt)
    comments = result.scalars().unique().all()

    items = []
    for comment in comments:
        reply_count = len(comment.replies) if comment.replies else 0
        comment_response = CommentResponse(
            id=comment.id,
            user_id=comment.user_id,
            post_id=comment.post_id,
            parent_id=comment.parent_id,
            content=comment.content,
            author=UserResponse(
                id=comment.author.id,
                email=comment.author.email,
                username=comment.author.username,
                is_active=comment.author.is_active,
                created_at=comment.author.created_at,
            ),
            created_at=comment.created_at,
            updated_at=comment.updated_at,
            reply_count=reply_count,
        )
        items.append(comment_response)

    pages = (total + size - 1) // size if total > 0 else 0

    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        size=size,
        pages=pages,
    )


@router.get("/{comment_id}", response_model=CommentResponse)
async def get_comment(
    comment_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get a single comment by ID with author and post details."""
    stmt = select(CommentModel).options(
        selectinload(CommentModel.author),
        selectinload(CommentModel.post),
        selectinload(CommentModel.replies).selectinload(CommentModel.author)
    ).where(CommentModel.id == comment_id)
    result = await db.execute(stmt)
    comment = result.scalar_one_or_none()

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found"
        )

    reply_count = len(comment.replies) if comment.replies else 0

    return CommentResponse(
        id=comment.id,
        user_id=comment.user_id,
        post_id=comment.post_id,
        parent_id=comment.parent_id,
        content=comment.content,
        author=UserResponse(
            id=comment.author.id,
            email=comment.author.email,
            username=comment.author.username,
            is_active=comment.author.is_active,
            created_at=comment.author.created_at,
        ),
        created_at=comment.created_at,
        updated_at=comment.updated_at,
        reply_count=reply_count,
    )


@router.post("", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
async def create_comment(
    comment_data: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new comment. Can optionally specify parent_id for nested replies."""
    # Validate post exists
    post_stmt = select(PostModel).where(PostModel.id == comment_data.post_id)
    result = await db.execute(post_stmt)
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )

    # Validate parent comment exists if specified
    if comment_data.parent_id:
        parent_stmt = select(CommentModel).where(CommentModel.id == comment_data.parent_id)
        result = await db.execute(parent_stmt)
        parent = result.scalar_one_or_none()
        if not parent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Parent comment not found"
            )
        # Ensure parent belongs to the same post
        if parent.post_id != comment_data.post_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Parent comment does not belong to the specified post"
            )

    new_comment = CommentModel(
        user_id=current_user.id,
        post_id=comment_data.post_id,
        parent_id=comment_data.parent_id,
        content=comment_data.content,
    )
    db.add(new_comment)
    await db.commit()
    await db.refresh(new_comment)

    # Build response
    response = CommentResponse(
        id=new_comment.id,
        user_id=new_comment.user_id,
        post_id=new_comment.post_id,
        parent_id=new_comment.parent_id,
        content=new_comment.content,
        author=UserResponse(
            id=current_user.id,
            email=current_user.email,
            username=current_user.username,
            is_active=current_user.is_active,
            created_at=current_user.created_at,
        ),
        created_at=new_comment.created_at,
        updated_at=new_comment.updated_at,
        reply_count=0,
    )
    return response


@router.put("/{comment_id}", response_model=CommentResponse)
async def update_comment(
    comment_id: int,
    comment_update: CommentUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a comment (owner only)."""
    stmt = select(CommentModel).where(CommentModel.id == comment_id)
    result = await db.execute(stmt)
    comment = result.scalar_one_or_none()

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found"
        )

    if comment.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only edit your own comments"
        )

    comment.content = comment_update.content
    await db.commit()
    await db.refresh(comment)

    # Count replies
    reply_count_stmt = select(func.count(CommentModel.id)).where(CommentModel.parent_id == comment.id)
    reply_count = await db.scalar(reply_count_stmt) or 0

    # Get author data
    author_stmt = select(User).where(User.id == comment.user_id)
    result = await db.execute(author_stmt)
    author = result.scalar_one()

    return CommentResponse(
        id=comment.id,
        user_id=comment.user_id,
        post_id=comment.post_id,
        parent_id=comment.parent_id,
        content=comment.content,
        author=UserResponse(
            id=author.id,
            email=author.email,
            username=author.username,
            is_active=author.is_active,
            created_at=author.created_at,
        ),
        created_at=comment.created_at,
        updated_at=comment.updated_at,
        reply_count=reply_count,
    )


@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a comment (owner only). Cascades to all replies."""
    stmt = select(CommentModel).where(CommentModel.id == comment_id)
    result = await db.execute(stmt)
    comment = result.scalar_one_or_none()

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found"
        )

    if comment.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own comments"
        )

    # Due to cascade="all, delete-orphan" on the relationship,
    # deleting the parent comment will automatically delete all replies
    await db.delete(comment)
    await db.commit()
    return None

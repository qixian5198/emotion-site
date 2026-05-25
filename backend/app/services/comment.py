"""Comment service layer: business logic for comments."""
from sqlalchemy.orm import Session
from app.models import Comment, Post
from app.schemas.comment import CommentCreate, CommentUpdate


def create_comment(db: Session, comment_create: CommentCreate, author_id: int) -> Comment:
    """Create a new comment on a post."""
    # Verify post exists
    post = db.query(Post).filter(Post.id == comment_create.post_id).first()
    if not post:
        return None
    comment = Comment(
        **comment_create.model_dump(),
        author_id=author_id,
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


def get_comment(db: Session, comment_id: int) -> Comment | None:
    """Fetch a comment by ID."""
    return db.query(Comment).filter(Comment.id == comment_id).first()


def get_comments(
    db: Session,
    post_id: int | None = None,
    skip: int = 0,
    limit: int = 20,
) -> list[Comment]:
    """Fetch comments, optionally filtered by post_id."""
    query = db.query(Comment)
    if post_id is not None:
        query = query.filter(Comment.post_id == post_id)
    return query.offset(skip).limit(limit).all()


def update_comment(db: Session, comment: Comment, comment_update: CommentUpdate) -> Comment:
    """Update an existing comment."""
    update_data = comment_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(comment, field, value)
    db.commit()
    db.refresh(comment)
    return comment


def delete_comment(db: Session, comment: Comment) -> None:
    """Delete a comment."""
    db.delete(comment)
    db.commit()

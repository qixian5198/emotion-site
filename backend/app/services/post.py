"""Post service layer: business logic for posts."""
from sqlalchemy.orm import Session
from app.models import Post, User
from app.schemas.post import PostCreate, PostUpdate, PostResponse


def create_post(db: Session, post_create: PostCreate, author_id: int) -> Post:
    """Create a new post."""
    post = Post(
        **post_create.model_dump(),
        author_id=author_id,
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return post


def get_post(db: Session, post_id: int) -> Post | None:
    """Fetch a post by ID."""
    return db.query(Post).filter(Post.id == post_id).first()


def get_posts(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    current_user: User | None = None,
) -> list[Post]:
    """Fetch posts with visibility rules."""
    query = db.query(Post)
    if current_user:
        # Authenticated users see their own posts (public or private) and all public posts from others
        query = query.filter((Post.is_public == True) | (Post.author_id == current_user.id))
    else:
        # Anonymous only see public posts
        query = query.filter(Post.is_public == True)
    return query.offset(skip).limit(limit).all()


def update_post(db: Session, post: Post, post_update: PostUpdate) -> Post:
    """Update an existing post."""
    update_data = post_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(post, field, value)
    db.commit()
    db.refresh(post)
    return post


def delete_post(db: Session, post: Post) -> None:
    """Delete a post."""
    db.delete(post)
    db.commit()

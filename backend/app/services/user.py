"""User service layer: business logic for user management."""
from sqlalchemy.orm import Session
from app.models import User
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.core.security import get_password_hash, verify_password


def get_user_by_username(db: Session, username: str) -> User | None:
    """Fetch user by username (case-insensitive)."""
    return db.query(User).filter(User.username == username.lower()).first()


def get_user_by_email(db: Session, email: str) -> User | None:
    """Fetch user by email (case-insensitive)."""
    return db.query(User).filter(User.email == email.lower()).first()


def get_user(db: Session, user_id: int) -> User | None:
    """Fetch user by ID."""
    return db.query(User).filter(User.id == user_id).first()


def create_user(db: Session, user_create: UserCreate) -> User:
    """Create a new user with hashed password."""
    # Normalization: lowercasing is handled by model validators
    hashed_password = get_password_hash(user_create.password)
    db_user = User(
        username=user_create.username,
        email=user_create.email,
        hashed_password=hashed_password,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def authenticate_user(db: Session, username: str, password: str) -> User | None:
    """Verify username and password; return user if valid, else None."""
    user = get_user_by_username(db, username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def update_user(db: Session, user: User, user_update: UserUpdate) -> User:
    """Update user profile (email and/or password)."""
    if user_update.email is not None:
        user.email = user_update.email
    if user_update.password is not None:
        user.hashed_password = get_password_hash(user_update.password)
    db.commit()
    db.refresh(user)
    return user

"""Initial database schema creation

Revision ID: e9a5b8c2d1
Revises: 
Create Date: 2025-05-25 10:15:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'e9a5b8c2d1'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('username', sa.String(50), nullable=False, unique=True),
        sa.Column('email', sa.String(100), nullable=False, unique=True),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('full_name', sa.String(100), nullable=True),
        sa.Column('is_active', sa.Boolean, server_default=sa.text('1'), nullable=False),
        sa.Column('is_verified', sa.Boolean, server_default=sa.text('0'), nullable=False),
        sa.Column('created_at', sa.DateTime, server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.Column('updated_at', sa.DateTime, server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
    )

    # Indexes for users
    op.create_index('idx_users_username', 'users', ['username'])
    op.create_index('idx_users_email', 'users', ['email'])
    op.create_index('idx_users_created_at', 'users', ['created_at'])

    # Create posts table
    op.create_table(
        'posts',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('content', sa.Text, nullable=False),
        sa.Column('emotion_type', sa.String(20), nullable=False),
        sa.Column('is_private', sa.Boolean, server_default=sa.text('0'), nullable=False),
        sa.Column('user_id', sa.Integer, sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('created_at', sa.DateTime, server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.Column('updated_at', sa.DateTime, server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
    )

    # Indexes for posts
    op.create_index('idx_posts_user_id', 'posts', ['user_id'])
    op.create_index('idx_posts_created_at', 'posts', ['created_at'])
    op.create_index('idx_posts_user_created', 'posts', ['user_id', 'created_at'], descending=['created_at'])
    op.create_index('idx_posts_emotion_created', 'posts', ['emotion_type', 'created_at'], descending=['created_at'])

    # Create comments table
    op.create_table(
        'comments',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('content', sa.Text, nullable=False),
        sa.Column('user_id', sa.Integer, sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('post_id', sa.Integer, sa.ForeignKey('posts.id', ondelete='CASCADE'), nullable=False),
        sa.Column('parent_id', sa.Integer, sa.ForeignKey('comments.id', ondelete='CASCADE'), nullable=True),
        sa.Column('created_at', sa.DateTime, server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.Column('updated_at', sa.DateTime, server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
    )

    # Indexes for comments
    op.create_index('idx_comments_user_id', 'comments', ['user_id'])
    op.create_index('idx_comments_post_id', 'comments', ['post_id'])
    op.create_index('idx_comments_parent_id', 'comments', ['parent_id'])
    op.create_index('idx_comments_created_at', 'comments', ['created_at'])
    op.create_index('idx_comments_post_created', 'comments', ['post_id', 'created_at'])
    op.create_index('idx_comments_user_post', 'comments', ['user_id', 'post_id'])

    # Create private_messages table
    op.create_table(
        'private_messages',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('content', sa.Text, nullable=False),
        sa.Column('sender_id', sa.Integer, sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('receiver_id', sa.Integer, sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('is_read', sa.Boolean, server_default=sa.text('0'), nullable=False),
        sa.Column('created_at', sa.DateTime, server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
    )

    # Check constraint to prevent sender == receiver (cannot be expressed directly in SQLite with CHECK,
    # but we can add it via exec for PostgreSQL; for SQLite, rely on application logic or trigger)
    # Using op.execute for database-specific constraints if needed
    if op.get_bind().dialect.name == 'postgresql':
        op.create_check_constraint(
            'ck_private_messages_sender_receiver_diff',
            'private_messages',
            sa.text('sender_id <> receiver_id')
        )

    # Indexes for private_messages
    op.create_index('idx_messages_sender_id', 'private_messages', ['sender_id'])
    op.create_index('idx_messages_receiver_id', 'private_messages', ['receiver_id'])
    op.create_index('idx_messages_created_at', 'private_messages', ['created_at'])
    op.create_index('idx_messages_receiver_unread_created',
                    'private_messages',
                    ['receiver_id', 'is_read', 'created_at'],
                    descending=['created_at'])
    op.create_index('idx_messages_sender_created',
                    'private_messages',
                    ['sender_id', 'created_at'],
                    descending=['created_at'])

    # Composite index for conversation queries (functional index for PostgreSQL; for SQLite we use a virtual column approach)
    if op.get_bind().dialect.name == 'postgresql':
        op.create_index(
            'idx_messages_conversation',
            'private_messages',
            [
                sa.text('LEAST(sender_id, receiver_id)'),
                sa.text('GREATEST(sender_id, receiver_id)'),
                'created_at'
            ],
            descending=['created_at']
        )
    else:
        # For SQLite, we can't use LEAST/GREATEST directly in an index definition via SQLAlchemy easily.
        # Instead, create a virtual/computed column and index it.
        # But we'll create a generic index on (sender_id, receiver_id, created_at) and another on (receiver_id, sender_id, created_at) to cover both directions.
        # That's two indexes but ensures fast lookups.
        op.create_index('idx_messages_sender_receiver_created',
                        'private_messages',
                        ['sender_id', 'receiver_id', 'created_at'],
                        descending=['created_at'])
        op.create_index('idx_messages_receiver_sender_created',
                        'private_messages',
                        ['receiver_id', 'sender_id', 'created_at'],
                        descending=['created_at'])


def downgrade() -> None:
    # Drop tables in reverse order (respecting foreign key dependencies)
    op.drop_table('private_messages')
    op.drop_table('comments')
    op.drop_table('posts')
    op.drop_table('users')

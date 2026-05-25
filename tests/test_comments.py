"""Tests for comments endpoints."""
import pytest
from httpx import AsyncClient

from tests.conftest import TestAuthHelper


class TestCommentsEndpoints:
    """Test suite for comments APIs."""

    async def test_create_comment(self, client: AsyncClient):
        """Test creating a comment on a post."""
        # Register and create a post
        await TestAuthHelper.register_user(
            client,
            email="commenter@example.com",
            username="commenter",
            password="password123"
        )
        login_resp = await TestAuthHelper.login_user(
            client,
            email="commenter@example.com",
            password="password123"
        )
        token = login_resp.json()["access_token"]
        headers = TestAuthHelper.get_auth_headers(token)

        # Create a post first
        post_resp = await client.post(
            "/posts",
            headers=headers,
            json={"content": "Post to comment on", "emotion_type": "happy"}
        )
        post_id = post_resp.json()["id"]

        # Create comment
        response = await client.post(
            "/comments",
            headers=headers,
            json={"content": "Great post!", "post_id": post_id}
        )
        assert response.status_code == 201
        data = response.json()
        assert data["content"] == "Great post!"
        assert data["post_id"] == post_id
        assert data["user_id"] is not None
        assert data["parent_id"] is None
        assert data["reply_count"] == 0

    async def test_create_comment_with_parent(self, client: AsyncClient):
        """Test creating a nested reply to a comment."""
        await TestAuthHelper.register_user(
            client,
            email="nested@example.com",
            username="nested",
            password="password123"
        )
        login_resp = await TestAuthHelper.login_user(
            client,
            email="nested@example.com",
            password="password123"
        )
        token = login_resp.json()["access_token"]
        headers = TestAuthHelper.get_auth_headers(token)

        # Create post
        post_resp = await client.post(
            "/posts",
            headers=headers,
            json={"content": "Post for nested comments", "emotion_type": "neutral"}
        )
        post_id = post_resp.json()["id"]

        # Create parent comment
        parent_resp = await client.post(
            "/comments",
            headers=headers,
            json={"content": "Parent comment", "post_id": post_id}
        )
        parent_id = parent_resp.json()["id"]

        # Create reply
        response = await client.post(
            "/comments",
            headers=headers,
            json={"content": "Child reply", "post_id": post_id, "parent_id": parent_id}
        )
        assert response.status_code == 201
        data = response.json()
        assert data["parent_id"] == parent_id

    async def test_create_comment_validation(self, client: AsyncClient):
        """Test comment creation validation errors."""
        await TestAuthHelper.register_user(
            client,
            email="valtest@example.com",
            username="valtest",
            password="password123"
        )
        login_resp = await TestAuthHelper.login_user(
            client,
            email="valtest@example.com",
            password="password123"
        )
        token = login_resp.json()["access_token"]
        headers = TestAuthHelper.get_auth_headers(token)

        # Missing post_id
        response = await client.post(
            "/comments",
            headers=headers,
            json={"content": "Comment without post"}
        )
        assert response.status_code == 422

        # Non-existent post
        response = await client.post(
            "/comments",
            headers=headers,
            json={"content": "Comment", "post_id": 99999}
        )
        assert response.status_code == 404

        # Non-existent parent
        response = await client.post(
            "/comments",
            headers=headers,
            json={"content": "Reply", "post_id": 1, "parent_id": 99999}
        )
        assert response.status_code == 404

        # Parent belongs to different post
        # Create two posts
        post1 = await client.post(
            "/posts",
            headers=headers,
            json={"content": "Post 1", "emotion_type": "happy"}
        )
        post1_id = post1.json()["id"]
        post2 = await client.post(
            "/posts",
            headers=headers,
            json={"content": "Post 2", "emotion_type": "sad"}
        )
        post2_id = post2.json()["id"]

        # Comment on post1
        comment = await client.post(
            "/comments",
            headers=headers,
            json={"content": "Comment on post1", "post_id": post1_id}
        )
        comment_id = comment.json()["id"]

        # Try to reply to that comment but on post2
        response = await client.post(
            "/comments",
            headers=headers,
            json={"content": "Invalid reply", "post_id": post2_id, "parent_id": comment_id}
        )
        assert response.status_code == 400
        assert "does not belong to the specified post" in response.json()["detail"]

    async def test_list_comments(self, client: AsyncClient):
        """Test listing comments with pagination."""
        await TestAuthHelper.register_user(
            client,
            email="listcommenter@example.com",
            username="listcommenter",
            password="password123"
        )
        login_resp = await TestAuthHelper.login_user(
            client,
            email="listcommenter@example.com",
            password="password123"
        )
        token = login_resp.json()["access_token"]
        headers = TestAuthHelper.get_auth_headers(token)

        # Create post
        post_resp = await client.post(
            "/posts",
            headers=headers,
            json={"content": "Post for listing comments", "emotion_type": "joy"}
        )
        post_id = post_resp.json()["id"]

        # Create multiple comments
        for i in range(5):
            await client.post(
                "/comments",
                headers=headers,
                json={"content": f"Comment {i}", "post_id": post_id}
            )

        response = await client.get(f"/comments?post_id={post_id}&page=1&size=10")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 5
        assert len(data["items"]) == 5

    async def test_update_comment(self, client: AsyncClient):
        """Test updating a comment (owner only)."""
        await TestAuthHelper.register_user(
            client,
            email="updatecommenter@example.com",
            username="updatecommenter",
            password="password123"
        )
        login_resp = await TestAuthHelper.login_user(
            client,
            email="updatecommenter@example.com",
            password="password123"
        )
        token = login_resp.json()["access_token"]
        headers = TestAuthHelper.get_auth_headers(token)

        # Create post and comment
        post_resp = await client.post(
            "/posts",
            headers=headers,
            json={"content": "Post for update", "emotion_type": "neutral"}
        )
        post_id = post_resp.json()["id"]

        comment_resp = await client.post(
            "/comments",
            headers=headers,
            json={"content": "Original comment", "post_id": post_id}
        )
        comment_id = comment_resp.json()["id"]

        # Update
        response = await client.put(
            f"/comments/{comment_id}",
            headers=headers,
            json={"content": "Updated comment"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["content"] == "Updated comment"

    async def test_update_comment_not_owner(self, client: AsyncClient):
        """Test that non-owner cannot update comment."""
        # User 1 creates comment
        await TestAuthHelper.register_user(
            client,
            email="commentowner@example.com",
            username="commentowner",
            password="password123"
        )
        login1 = await TestAuthHelper.login_user(
            client,
            email="commentowner@example.com",
            password="password123"
        )
        token1 = login1.json()["access_token"]
        headers1 = TestAuthHelper.get_auth_headers(token1)

        post_resp = await client.post(
            "/posts",
            headers=headers1,
            json={"content": "Post", "emotion_type": "neutral"}
        )
        post_id = post_resp.json()["id"]

        comment_resp = await client.post(
            "/comments",
            headers=headers1,
            json={"content": "Owner comment", "post_id": post_id}
        )
        comment_id = comment_resp.json()["id"]

        # User 2 tries to update
        await TestAuthHelper.register_user(
            client,
            email="intruder@example.com",
            username="intruder",
            password="password123"
        )
        login2 = await TestAuthHelper.login_user(
            client,
            email="intruder@example.com",
            password="password123"
        )
        token2 = login2.json()["access_token"]
        headers2 = TestAuthHelper.get_auth_headers(token2)

        response = await client.put(
            f"/comments/{comment_id}",
            headers=headers2,
            json={"content": "Hacked!"}
        )
        assert response.status_code == 403

    async def test_delete_comment(self, client: AsyncClient):
        """Test deleting a comment (owner only) with cascade to replies."""
        await TestAuthHelper.register_user(
            client,
            email="deletecommenter@example.com",
            username="deletecommenter",
            password="password123"
        )
        login_resp = await TestAuthHelper.login_user(
            client,
            email="deletecommenter@example.com",
            password="password123"
        )
        token = login_resp.json()["access_token"]
        headers = TestAuthHelper.get_auth_headers(token)

        # Create post and comment with a reply
        post_resp = await client.post(
            "/posts",
            headers=headers,
            json={"content": "Post for deletion test", "emotion_type": "neutral"}
        )
        post_id = post_resp.json()["id"]

        parent_resp = await client.post(
            "/comments",
            headers=headers,
            json={"content": "Parent", "post_id": post_id}
        )
        parent_id = parent_resp.json()["id"]

        await client.post(
            "/comments",
            headers=headers,
            json={"content": "Reply", "post_id": post_id, "parent_id": parent_id}
        )

        # Delete parent comment
        response = await client.delete(f"/comments/{parent_id}", headers=headers)
        assert response.status_code == 204

        # Parent should be gone
        get_parent = await client.get(f"/comments/{parent_id}")
        assert get_parent.status_code == 404

        # Reply should also be gone (cascade)
        # We'd need to query to confirm, but listing comments shouldn't return it
        comments_resp = await client.get(f"/comments?post_id={post_id}")
        assert comments_resp.json()["total"] == 0

    async def test_comment_requires_auth(self, client: AsyncClient):
        """Test that comment creation requires authentication."""
        response = await client.post(
            "/comments",
            json={"content": "Unauthenticated", "post_id": 1}
        )
        assert response.status_code == 403

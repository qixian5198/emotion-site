"""Tests for posts endpoints."""
import pytest
from httpx import AsyncClient

from tests.conftest import TestAuthHelper


class TestPostsEndpoints:
    """Test suite for posts APIs."""

    async def test_create_post(self, client: AsyncClient):
        """Test creating a new post."""
        # Register and login
        await TestAuthHelper.register_user(
            client,
            email="postauthor@example.com",
            username="postauthor",
            password="password123"
        )
        login_resp = await TestAuthHelper.login_user(
            client,
            email="postauthor@example.com",
            password="password123"
        )
        token = login_resp.json()["access_token"]
        headers = TestAuthHelper.get_auth_headers(token)

        response = await client.post(
            "/posts",
            headers=headers,
            json={"content": "I'm feeling happy today!", "emotion_type": "happy"}
        )
        assert response.status_code == 201
        data = response.json()
        assert data["content"] == "I'm feeling happy today!"
        assert data["emotion_type"] == "happy"
        assert data["user_id"] is not None
        assert "author" in data
        assert data["comment_count"] == 0

    async def test_create_post_unauthenticated(self, client: AsyncClient):
        """Test creating a post without authentication."""
        response = await client.post(
            "/posts",
            json={"content": "No auth", "emotion_type": "sad"}
        )
        assert response.status_code == 403

    async def test_list_posts(self, client: AsyncClient):
        """Test listing posts with pagination."""
        # Create some posts first
        await TestAuthHelper.register_user(
            client,
            email="listauthor@example.com",
            username="listauthor",
            password="password123"
        )
        login_resp = await TestAuthHelper.login_user(
            client,
            email="listauthor@example.com",
            password="password123"
        )
        token = login_resp.json()["access_token"]
        headers = TestAuthHelper.get_auth_headers(token)

        # Create multiple posts
        for i in range(5):
            await client.post(
                "/posts",
                headers=headers,
                json={"content": f"Post {i}", "emotion_type": "happy"}
            )

        response = await client.get("/posts?page=1&size=10")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert len(data["items"]) == 5
        assert data["total"] == 5
        assert data["page"] == 1
        assert data["pages"] == 1

    async def test_list_posts_filter_by_emotion(self, client: AsyncClient):
        """Test filtering posts by emotion type."""
        await TestAuthHelper.register_user(
            client,
            email="filterauthor@example.com",
            username="filterauthor",
            password="password123"
        )
        login_resp = await TestAuthHelper.login_user(
            client,
            email="filterauthor@example.com",
            password="password123"
        )
        token = login_resp.json()["access_token"]
        headers = TestAuthHelper.get_auth_headers(token)

        # Create posts with different emotions
        await client.post(
            "/posts",
            headers=headers,
            json={"content": "Happy post", "emotion_type": "happy"}
        )
        await client.post(
            "/posts",
            headers=headers,
            json={"content": "Sad post", "emotion_type": "sad"}
        )
        await client.post(
            "/posts",
            headers=headers,
            json={"content": "Happy post 2", "emotion_type": "happy"}
        )

        response = await client.get("/posts?emotion_type=happy")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        for post in data["items"]:
            assert post["emotion_type"] == "happy"

    async def test_get_post(self, client: AsyncClient):
        """Test getting a single post."""
        # Create a post first
        await TestAuthHelper.register_user(
            client,
            email="getpostauthor@example.com",
            username="getpostauthor",
            password="password123"
        )
        login_resp = await TestAuthHelper.login_user(
            client,
            email="getpostauthor@example.com",
            password="password123"
        )
        token = login_resp.json()["access_token"]
        headers = TestAuthHelper.get_auth_headers(token)

        create_resp = await client.post(
            "/posts",
            headers=headers,
            json={"content": "Get me!", "emotion_type": "excited"}
        )
        post_id = create_resp.json()["id"]

        response = await client.get(f"/posts/{post_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == post_id
        assert data["content"] == "Get me!"

    async def test_get_nonexistent_post(self, client: AsyncClient):
        """Test getting a post that doesn't exist."""
        response = await client.get("/posts/99999")
        assert response.status_code == 404

    async def test_update_post(self, client: AsyncClient):
        """Test updating a post (owner only)."""
        # Create post
        await TestAuthHelper.register_user(
            client,
            email="updateauthor@example.com",
            username="updateauthor",
            password="password123"
        )
        login_resp = await TestAuthHelper.login_user(
            client,
            email="updateauthor@example.com",
            password="password123"
        )
        token = login_resp.json()["access_token"]
        headers = TestAuthHelper.get_auth_headers(token)

        create_resp = await client.post(
            "/posts",
            headers=headers,
            json={"content": "Original content", "emotion_type": "neutral"}
        )
        post_id = create_resp.json()["id"]

        # Update
        response = await client.put(
            f"/posts/{post_id}",
            headers=headers,
            json={"content": "Updated content", "emotion_type": "happy"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["content"] == "Updated content"
        assert data["emotion_type"] == "happy"

    async def test_update_post_not_owner(self, client: AsyncClient):
        """Test that non-owner cannot update a post."""
        # Create user1 and their post
        await TestAuthHelper.register_user(
            client,
            email="owner@example.com",
            username="owner",
            password="password123"
        )
        login1 = await TestAuthHelper.login_user(
            client,
            email="owner@example.com",
            password="password123"
        )
        token1 = login1.json()["access_token"]
        headers1 = TestAuthHelper.get_auth_headers(token1)

        create_resp = await client.post(
            "/posts",
            headers=headers1,
            json={"content": "Owner's post", "emotion_type": "sad"}
        )
        post_id = create_resp.json()["id"]

        # Create user2 and try to update
        await TestAuthHelper.register_user(
            client,
            email="trespasser@example.com",
            username="trespasser",
            password="password123"
        )
        login2 = await TestAuthHelper.login_user(
            client,
            email="trespasser@example.com",
            password="password123"
        )
        token2 = login2.json()["access_token"]
        headers2 = TestAuthHelper.get_auth_headers(token2)

        response = await client.put(
            f"/posts/{post_id}",
            headers=headers2,
            json={"content": "Hacked!", "emotion_type": "happy"}
        )
        assert response.status_code == 403

    async def test_delete_post(self, client: AsyncClient):
        """Test deleting a post (owner only)."""
        # Create post
        await TestAuthHelper.register_user(
            client,
            email="deleteauthor@example.com",
            username="deleteauthor",
            password="password123"
        )
        login_resp = await TestAuthHelper.login_user(
            client,
            email="deleteauthor@example.com",
            password="password123"
        )
        token = login_resp.json()["access_token"]
        headers = TestAuthHelper.get_auth_headers(token)

        create_resp = await client.post(
            "/posts",
            headers=headers,
            json={"content": "Delete me", "emotion_type": "angry"}
        )
        post_id = create_resp.json()["id"]

        # Delete
        response = await client.delete(f"/posts/{post_id}", headers=headers)
        assert response.status_code == 204

        # Verify gone
        get_resp = await client.get(f"/posts/{post_id}")
        assert get_resp.status_code == 404

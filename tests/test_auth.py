"""Tests for authentication endpoints."""
import pytest
from httpx import AsyncClient

from tests.conftest import TestAuthHelper


class TestAuthEndpoints:
    """Test suite for authentication APIs."""

    async def test_register_success(self, client: AsyncClient):
        """Test successful user registration."""
        response = await TestAuthHelper.register_user(
            client,
            email="test@example.com",
            username="testuser",
            password="securepassword123"
        )
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "test@example.com"
        assert data["username"] == "testuser"
        assert "id" in data
        assert "created_at" in data
        assert "hashed_password" not in data  # password should not be returned

    async def test_register_duplicate_email(self, client: AsyncClient):
        """Test registration with existing email."""
        # First register
        await TestAuthHelper.register_user(
            client,
            email="duplicate@example.com",
            username="user1",
            password="password123"
        )
        # Try same email with different username
        response = await TestAuthHelper.register_user(
            client,
            email="duplicate@example.com",
            username="user2",
            password="password123"
        )
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"]

    async def test_register_duplicate_username(self, client: AsyncClient):
        """Test registration with existing username."""
        await TestAuthHelper.register_user(
            client,
            email="unique1@example.com",
            username="shareduser",
            password="password123"
        )
        response = await TestAuthHelper.register_user(
            client,
            email="unique2@example.com",
            username="shareduser",
            password="password123"
        )
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"]

    async def test_register_invalid_email(self, client: AsyncClient):
        """Test registration with invalid email format."""
        response = await TestAuthHelper.register_user(
            client,
            email="notanemail",
            username="validuser",
            password="password123"
        )
        assert response.status_code == 422  # Validation error

    async def test_register_password_too_short(self, client: AsyncClient):
        """Test registration with password below minimum length."""
        response = await TestAuthHelper.register_user(
            client,
            email="test@example.com",
            username="testuser",
            password="short"
        )
        assert response.status_code == 422

    async def test_login_success(self, client: AsyncClient):
        """Test successful login."""
        # Register first
        await TestAuthHelper.register_user(
            client,
            email="login@example.com",
            username="loginuser",
            password="mypassword123"
        )
        # Login
        response = await TestAuthHelper.login_user(
            client,
            email="login@example.com",
            password="mypassword123"
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    async def test_login_wrong_password(self, client: AsyncClient):
        """Test login with incorrect password."""
        await TestAuthHelper.register_user(
            client,
            email="logintest@example.com",
            username="logintest",
            password="correctpassword"
        )
        response = await TestAuthHelper.login_user(
            client,
            email="logintest@example.com",
            password="wrongpassword"
        )
        assert response.status_code == 401
        assert "Incorrect email or password" in response.json()["detail"]

    async def test_login_nonexistent_user(self, client: AsyncClient):
        """Test login with non-existent user."""
        response = await TestAuthHelper.login_user(
            client,
            email="nonexistent@example.com",
            password="anypassword"
        )
        assert response.status_code == 401

    async def test_get_current_user(self, client: AsyncClient):
        """Test getting current user profile."""
        # Register and login
        await TestAuthHelper.register_user(
            client,
            email="me@example.com",
            username="meuser",
            password="password123"
        )
        login_resp = await TestAuthHelper.login_user(
            client,
            email="me@example.com",
            password="password123"
        )
        token = login_resp.json()["access_token"]
        headers = TestAuthHelper.get_auth_headers(token)

        response = await client.get("/auth/me", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "meuser"
        assert data["email"] == "me@example.com"

    async def test_update_user_profile(self, client: AsyncClient):
        """Test updating user profile."""
        await TestAuthHelper.register_user(
            client,
            email="update@example.com",
            username="updateuser",
            password="password123"
        )
        login_resp = await TestAuthHelper.login_user(
            client,
            email="update@example.com",
            password="password123"
        )
        token = login_resp.json()["access_token"]
        headers = TestAuthHelper.get_auth_headers(token)

        response = await client.put(
            "/auth/me",
            headers=headers,
            json={"username": "newname", "email": "newemail@example.com"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "newname"
        assert data["email"] == "newemail@example.com"

    async def test_logout(self, client: AsyncClient):
        """Test logout endpoint (should return 204)."""
        await TestAuthHelper.register_user(
            client,
            email="logout@example.com",
            username="logoutuser",
            password="password123"
        )
        login_resp = await TestAuthHelper.login_user(
            client,
            email="logout@example.com",
            password="password123"
        )
        token = login_resp.json()["access_token"]
        headers = TestAuthHelper.get_auth_headers(token)

        response = await client.post("/auth/logout", headers=headers)
        assert response.status_code == 204

    async def test_unauthorized_access(self, client: AsyncClient):
        """Test accessing protected endpoints without token."""
        response = await client.get("/auth/me")
        assert response.status_code == 403  # FastAPI security returns 403 for missing credentials

    async def test_invalid_token(self, client: AsyncClient):
        """Test accessing protected endpoints with invalid token."""
        headers = {"Authorization": "Bearer invalidtoken123"}
        response = await client.get("/auth/me", headers=headers)
        assert response.status_code == 401

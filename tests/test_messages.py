"""Tests for private messaging endpoints."""
import pytest
from httpx import AsyncClient

from tests.conftest import TestAuthHelper


class TestMessagesEndpoints:
    """Test suite for private message APIs."""

    async def test_send_message(self, client: AsyncClient):
        """Test sending a private message."""
        # Create two users
        # Sender
        await TestAuthHelper.register_user(
            client,
            email="sender@example.com",
            username="sender",
            password="password123"
        )
        sender_login = await TestAuthHelper.login_user(
            client,
            email="sender@example.com",
            password="password123"
        )
        sender_token = sender_login.json()["access_token"]
        sender_headers = TestAuthHelper.get_auth_headers(sender_token)

        # Receiver
        await TestAuthHelper.register_user(
            client,
            email="receiver@example.com",
            username="receiver",
            password="password123"
        )

        response = await client.post(
            "/messages",
            headers=sender_headers,
            json={"receiver_id": 2, "content": "Hello, how are you?"}
        )
        assert response.status_code == 201
        data = response.json()
        assert data["content"] == "Hello, how are you?"
        assert data["sender_id"] == 1  # Assuming sender ID is 1 from registration order
        assert data["receiver_id"] == 2
        assert data["is_read"] is False
        assert "sender" in data
        assert "receiver" in data

    async def test_send_message_to_nonexistent_user(self, client: AsyncClient):
        """Test sending a message to non-existent user."""
        await TestAuthHelper.register_user(
            client,
            email="onlysender@example.com",
            username="onlysender",
            password="password123"
        )
        login = await TestAuthHelper.login_user(
            client,
            email="onlysender@example.com",
            password="password123"
        )
        token = login.json()["access_token"]
        headers = TestAuthHelper.get_auth_headers(token)

        response = await client.post(
            "/messages",
            headers=headers,
            json={"receiver_id": 999, "content": "Will fail"}
        )
        assert response.status_code == 404
        assert "Receiver not found" in response.json()["detail"]

    async def test_send_message_to_self(self, client: AsyncClient):
        """Test that user cannot send message to themselves."""
        await TestAuthHelper.register_user(
            client,
            email="self@example.com",
            username="selfuser",
            password="password123"
        )
        login = await TestAuthHelper.login_user(
            client,
            email="self@example.com",
            password="password123"
        )
        token = login.json()["access_token"]
        headers = TestAuthHelper.get_auth_headers(token)

        response = await client.post(
            "/messages",
            headers=headers,
            json={"receiver_id": 1, "content": "Cannot send to self"}
        )
        assert response.status_code == 400
        assert "Cannot send message to yourself" in response.json()["detail"]

    async def test_send_message_unauthenticated(self, client: AsyncClient):
        """Test sending message without authentication."""
        response = await client.post(
            "/messages",
            json={"receiver_id": 1, "content": "No auth"}
        )
        assert response.status_code == 403

    async def test_get_inbox(self, client: AsyncClient):
        """Test receiving messages in inbox."""
        # Create two users and send message
        await TestAuthHelper.register_user(
            client,
            email="inboxsender@example.com",
            username="inboxsender",
            password="password123"
        )
        sender_login = await TestAuthHelper.login_user(
            client,
            email="inboxsender@example.com",
            password="password123"
        )
        sender_token = sender_login.json()["access_token"]
        sender_headers = TestAuthHelper.get_auth_headers(sender_token)

        await TestAuthHelper.register_user(
            client,
            email="inboxreceiver@example.com",
            username="inboxreceiver",
            password="password123"
        )
        receiver_login = await TestAuthHelper.login_user(
            client,
            email="inboxreceiver@example.com",
            password="password123"
        )
        receiver_token = receiver_login.json()["access_token"]
        receiver_headers = TestAuthHelper.get_auth_headers(receiver_token)

        # Send message
        send_resp = await client.post(
            "/messages",
            headers=sender_headers,
            json={"receiver_id": 2, "content": "Inbox test"}
        )
        assert send_resp.status_code == 201

        # Check inbox
        response = await client.get("/messages/inbox", headers=receiver_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1
        assert len(data["items"]) >= 1
        assert data["items"][0]["content"] == "Inbox test"

    async def test_get_sent_messages(self, client: AsyncClient):
        """Test viewing sent messages."""
        # Create users and send message
        await TestAuthHelper.register_user(
            client,
            email="senda@example.com",
            username="senda",
            password="password123"
        )
        login_a = await TestAuthHelper.login_user(
            client,
            email="senda@example.com",
            password="password123"
        )
        token_a = login_a.json()["access_token"]
        headers_a = TestAuthHelper.get_auth_headers(token_a)

        await TestAuthHelper.register_user(
            client,
            email="sendb@example.com",
            username="sendb",
            password="password123"
        )

        # Send a few messages
        for i in range(3):
            await client.post(
                "/messages",
                headers=headers_a,
                json={"receiver_id": 2, "content": f"Sent message {i}"}
            )

        response = await client.get("/messages/sent", headers=headers_a)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 3
        assert len(data["items"]) >= 3

    async def test_get_message_detail(self, client: AsyncClient):
        """Test getting a specific message."""
        # Users and message
        await TestAuthHelper.register_user(
            client,
            email="detailsender@example.com",
            username="detailsender",
            password="password123"
        )
        sender_login = await TestAuthHelper.login_user(
            client,
            email="detailsender@example.com",
            password="password123"
        )
        sender_token = sender_login.json()["access_token"]
        sender_headers = TestAuthHelper.get_auth_headers(sender_token)

        await TestAuthHelper.register_user(
            client,
            email="detailreceiver@example.com",
            username="detailreceiver",
            password="password123"
        )
        receiver_login = await TestAuthHelper.login_user(
            client,
            email="detailreceiver@example.com",
            password="password123"
        )
        receiver_token = receiver_login.json()["access_token"]
        receiver_headers = TestAuthHelper.get_auth_headers(receiver_token)

        # Send message
        send_resp = await client.post(
            "/messages",
            headers=sender_headers,
            json={"receiver_id": 2, "content": "Detail test"}
        )
        message_id = send_resp.json()["id"]

        # Sender can view
        sender_view = await client.get(f"/messages/{message_id}", headers=sender_headers)
        assert sender_view.status_code == 200
        assert sender_view.json()["content"] == "Detail test"

        # Receiver can view (and should mark as read)
        receiver_view = await client.get(f"/messages/{message_id}", headers=receiver_headers)
        assert receiver_view.status_code == 200
        data = receiver_view.json()
        assert data["is_read"] is True  # should auto-mark as read

        # Third user cannot view
        await TestAuthHelper.register_user(
            client,
            email="third@example.com",
            username="third",
            password="password123"
        )
        third_login = await TestAuthHelper.login_user(
            client,
            email="third@example.com",
            password="password123"
        )
        third_token = third_login.json()["access_token"]
        third_headers = TestAuthHelper.get_auth_headers(third_token)

        third_view = await client.get(f"/messages/{message_id}", headers=third_headers)
        assert third_view.status_code == 403

    async def test_mark_as_read(self, client: AsyncClient):
        """Test explicitly marking a message as read."""
        await TestAuthHelper.register_user(
            client,
            email="read sender@example.com",
            username="read sender",
            password="password123"
        )
        sender_login = await TestAuthHelper.login_user(
            client,
            email="read sender@example.com",
            password="password123"
        )
        sender_token = sender_login.json()["access_token"]
        sender_headers = TestAuthHelper.get_auth_headers(sender_token)

        await TestAuthHelper.register_user(
            client,
            email="readreceiver@example.com",
            username="readreceiver",
            password="password123"
        )
        receiver_login = await TestAuthHelper.login_user(
            client,
            email="readreceiver@example.com",
            password="password123"
        )
        receiver_token = receiver_login.json()["access_token"]
        receiver_headers = TestAuthHelper.get_auth_headers(receiver_token)

        # Send message
        send_resp = await client.post(
            "/messages",
            headers=sender_headers,
            json={"receiver_id": 2, "content": "Mark read test"}
        )
        message_id = send_resp.json()["id"]

        # Get message (should auto-mark as read for receiver)
        await client.get(f"/messages/{message_id}", headers=receiver_headers)

        # Explicitly mark as read again
        response = await client.post(f"/messages/{message_id}/read", headers=receiver_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["is_read"] is True

    async def test_mark_as_read_not_receiver(self, client: AsyncClient):
        """Test that only receiver can mark message as read."""
        await TestAuthHelper.register_user(
            client,
            email="s1@example.com",
            username="s1",
            password="password123"
        )
        login1 = await TestAuthHelper.login_user(
            client,
            email="s1@example.com",
            password="password123"
        )
        token1 = login1.json()["access_token"]
        headers1 = TestAuthHelper.get_auth_headers(token1)

        await TestAuthHelper.register_user(
            client,
            email="s2@example.com",
            username="s2",
            password="password123"
        )
        login2 = await TestAuthHelper.login_user(
            client,
            email="s2@example.com",
            password="password123"
        )
        token2 = login2.json()["access_token"]
        headers2 = TestAuthHelper.get_auth_headers(token2)

        # Send message from user1 to user2
        send_resp = await client.post(
            "/messages",
            headers=headers1,
            json={"receiver_id": 2, "content": "Test"}
        )
        message_id = send_resp.json()["id"]

        # Sender tries to mark as read (should fail)
        response = await client.post(f"/messages/{message_id}/read", headers=headers1)
        assert response.status_code == 403

        # Receiver can mark
        response2 = await client.post(f"/messages/{message_id}/read", headers=headers2)
        assert response2.status_code == 200

    async def test_inbox_unread_filter(self, client: AsyncClient):
        """Test filtering inbox for unread messages only."""
        await TestAuthHelper.register_user(
            client,
            email="unreadsender@example.com",
            username="unreadsender",
            password="password123"
        )
        sender_login = await TestAuthHelper.login_user(
            client,
            email="unreadsender@example.com",
            password="password123"
        )
        sender_token = sender_login.json()["access_token"]
        sender_headers = TestAuthHelper.get_auth_headers(sender_token)

        await TestAuthHelper.register_user(
            client,
            email="unreadreceiver@example.com",
            username="unreadreceiver",
            password="password123"
        )
        receiver_login = await TestAuthHelper.login_user(
            client,
            email="unreadreceiver@example.com",
            password="password123"
        )
        receiver_token = receiver_login.json()["access_token"]
        receiver_headers = TestAuthHelper.get_auth_headers(receiver_token)

        # Send two messages
        await client.post(
            "/messages",
            headers=sender_headers,
            json={"receiver_id": 2, "content": "Unread 1"}
        )
        await client.post(
            "/messages",
            headers=sender_headers,
            json={"receiver_id": 2, "content": "Unread 2"}
        )

        # Get unread only
        response = await client.get("/messages/inbox?unread_only=true", headers=receiver_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2

        # Read one
        first_msg_id = data["items"][0]["id"]
        await client.get(f"/messages/{first_msg_id}", headers=receiver_headers)

        # Unread only should now return 1
        response2 = await client.get("/messages/inbox?unread_only=true", headers=receiver_headers)
        assert response2.json()["total"] == 1

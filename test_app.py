import pytest
from fastapi.testclient import TestClient

import app as chatbot

test_client = TestClient(chatbot.app)


def setup_function():
    chatbot.history.clear()


def test_reply_and_session_history(monkeypatch):
    calls = []

    def fake_chat(**kwargs):
        calls.append(kwargs)
        return iter(
            [
                {"message": {"content": "Hi"}},
                {"message": {"content": "!"}},
            ]
        )

    monkeypatch.setattr(chatbot.client, "chat", fake_chat)
    for message in ("hello", "how are you?"):
        response = test_client.post(
            "/chat",
            json={"session_id": "session-one", "message": message},
        )
        assert response.text == "Hi!"
        assert response.headers["content-type"].startswith("text/plain")

    assert calls[0]["stream"] is True
    assert calls[0]["options"] == {"num_predict": 400}
    assert calls[0]["messages"] == [
        chatbot.SYSTEM,
        {"role": "user", "content": "hello"},
    ]
    assert calls[1]["messages"] == [
        chatbot.SYSTEM,
        {"role": "user", "content": "hello"},
        {"role": "assistant", "content": "Hi!"},
        {"role": "user", "content": "how are you?"},
    ]
    test_client.post(
        "/chat",
        json={"session_id": "session-two", "message": "new conversation"},
    )
    assert calls[2]["messages"] == [
        chatbot.SYSTEM,
        {"role": "user", "content": "new conversation"}
    ]


def test_history_keeps_last_ten_messages(monkeypatch):
    calls = []

    def fake_chat(**kwargs):
        calls.append(kwargs["messages"])
        return iter(
            [{"message": {"content": f"reply {len(calls)}"}}]
        )

    monkeypatch.setattr(chatbot.client, "chat", fake_chat)
    for index in range(6):
        test_client.post(
            "/chat",
            json={"session_id": "session-one", "message": f"message {index}"},
        )

    assert len(chatbot.history["session-one"]) == 10
    assert calls[-1] == [
        chatbot.SYSTEM,
        {"role": "user", "content": "message 0"},
        {"role": "assistant", "content": "reply 1"},
        {"role": "user", "content": "message 1"},
        {"role": "assistant", "content": "reply 2"},
        {"role": "user", "content": "message 2"},
        {"role": "assistant", "content": "reply 3"},
        {"role": "user", "content": "message 3"},
        {"role": "assistant", "content": "reply 4"},
        {"role": "user", "content": "message 4"},
        {"role": "assistant", "content": "reply 5"},
        {"role": "user", "content": "message 5"},
    ]
    assert chatbot.history["session-one"][0] == {
        "role": "user",
        "content": "message 1",
    }


def test_failure_before_first_chunk_returns_503_without_saving(monkeypatch):
    def fake_chat(**kwargs):
        def chunks():
            yield from ()
            raise ConnectionError("offline")

        return chunks()

    monkeypatch.setattr(chatbot.client, "chat", fake_chat)
    response = test_client.post(
        "/chat",
        json={"session_id": "session-one", "message": "hello"},
    )
    assert response.status_code == 503
    assert chatbot.history == {}


def test_failed_stream_does_not_save_partial_reply(monkeypatch):
    def fake_chat(**kwargs):
        def chunks():
            yield {"message": {"content": "partial"}}
            assert chatbot.history == {}
            raise ConnectionError("offline")

        return chunks()

    monkeypatch.setattr(chatbot.client, "chat", fake_chat)
    with pytest.raises(Exception):
        test_client.post(
            "/chat",
            json={"session_id": "session-one", "message": "hello"},
        )

    assert chatbot.history == {}


def test_required_fields_and_length_limits():
    missing_session = test_client.post("/chat", json={"message": "hello"})
    long_session = test_client.post(
        "/chat",
        json={"session_id": "s" * 65, "message": "hello"},
    )
    blank_message = test_client.post(
        "/chat",
        json={"session_id": "session-one", "message": "   "},
    )
    long_message = test_client.post(
        "/chat",
        json={"session_id": "session-one", "message": "m" * 1001},
    )

    assert missing_session.status_code == 422
    assert long_session.status_code == 422
    assert blank_message.status_code == 422
    assert long_message.status_code == 422


def test_static_frontend_is_served():
    response = test_client.get("/")
    assert response.status_code == 200
    assert "Local Ollama Chat" in response.text
    assert "Verify important information before relying on it." in response.text
    assert "Developed by NTCED · Built with Llama" in response.text


def test_static_file_is_served():
    response = test_client.get("/style.css")
    assert response.status_code == 200
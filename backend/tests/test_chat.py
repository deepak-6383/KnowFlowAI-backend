"""Tests for the chat endpoint. Ollama is always mocked."""

import json
from collections.abc import Callable

import httpx2
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.v1.chat import get_llm_service
from app.services.llm import LLMService

URL = "/api/v1/chat"
Handler = Callable[[httpx2.Request], httpx2.Response]
MockOllama = Callable[[Handler], None]


@pytest.fixture
def mock_ollama(app: FastAPI) -> MockOllama:
    """Replace the network layer, so the real service code is still tested."""

    def install(handler: Handler) -> None:
        client = httpx2.AsyncClient(
            base_url="http://ollama.test", transport=httpx2.MockTransport(handler)
        )
        service = LLMService(client, "test-model")
        app.dependency_overrides[get_llm_service] = lambda: service

    return install


def test_chat_returns_answer_without_reasoning(
    client: TestClient, mock_ollama: MockOllama
) -> None:
    sent: list[httpx2.Request] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        sent.append(request)
        message = {"content": " AI is... ", "thinking": "private reasoning"}
        return httpx2.Response(200, json={"message": message})

    mock_ollama(handler)
    response = client.post(URL, json={"message": "  What is AI?  "})

    assert response.status_code == 200
    assert response.json() == {"answer": "AI is...", "model": "test-model"}
    assert sent[0].url.path == "/api/chat"
    assert json.loads(sent[0].content) == {
        "model": "test-model",
        "messages": [{"role": "user", "content": "What is AI?"}],
        "stream": False,
    }


@pytest.mark.parametrize(
    "body",
    [
        {"message": ""},
        {"message": "   "},
        {"message": "x" * 4001},
        {"message": 123},
        {},
        {"message": "Hi", "model": "other-model"},
    ],
    ids=["empty", "blank", "too-long", "wrong-type", "missing", "model-override"],
)
def test_invalid_body_never_reaches_ollama(
    client: TestClient, mock_ollama: MockOllama, body: dict[str, object]
) -> None:
    calls: list[httpx2.Request] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        calls.append(request)
        return httpx2.Response(200, json={"message": {"content": "Hi"}})

    mock_ollama(handler)

    assert client.post(URL, json=body).status_code == 422
    assert calls == []


@pytest.mark.parametrize(
    ("error", "status"),
    [
        (httpx2.ConnectError("secret-host refused"), 503),
        (httpx2.ConnectTimeout("secret-host"), 503),
        (httpx2.RemoteProtocolError("secret-host"), 503),
        (httpx2.ReadTimeout("secret-host"), 504),
    ],
    ids=["refused", "connect-timeout", "disconnected", "read-timeout"],
)
def test_network_failures(
    client: TestClient, mock_ollama: MockOllama, error: Exception, status: int
) -> None:
    def handler(request: httpx2.Request) -> httpx2.Response:
        raise error

    mock_ollama(handler)
    response = client.post(URL, json={"message": "Hi"})

    assert response.status_code == status
    assert "secret-host" not in response.text


@pytest.mark.parametrize(
    "reply",
    [
        httpx2.Response(404, json={"error": "secret: model not found"}),
        httpx2.Response(500, json={"error": "secret crash"}),
        httpx2.Response(200, text="secret, not json"),
        httpx2.Response(200, json={"unexpected": "secret"}),
        httpx2.Response(200, json={"message": {"content": "  "}}),
    ],
    ids=["model-missing", "server-error", "not-json", "wrong-shape", "empty-answer"],
)
def test_bad_ollama_replies(
    client: TestClient, mock_ollama: MockOllama, reply: httpx2.Response
) -> None:
    mock_ollama(lambda request: reply)
    response = client.post(URL, json={"message": "Hi"})

    assert response.status_code == 502
    assert "secret" not in response.text

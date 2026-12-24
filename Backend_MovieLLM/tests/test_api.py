import os
import sys
from types import SimpleNamespace as NS

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ.setdefault("OPENAI_API_KEY", "not-a-real-key")
import main  # noqa: E402
import rate_limit  # noqa: E402
from rate_limit import RateLimiter  # noqa: E402


@pytest.fixture
def client(monkeypatch):
    reply = NS(choices=[NS(message=NS(content="Title: Test"))])
    monkeypatch.setattr(main, "client", NS(chat=NS(completions=NS(create=lambda **k: reply))))
    monkeypatch.setattr(rate_limit, "limiter", RateLimiter(3, 100))
    return TestClient(main.app)


def test_answers_and_then_limits(client):
    for _ in range(3):
        assert client.post("/info", json={"name": "Inception"}).json() == {"summary": "Title: Test"}
    assert client.post("/info", json={"name": "Inception"}).status_code == 429


@pytest.mark.parametrize("name", ["", "x" * 201])
def test_name_length(client, name):
    assert client.post("/info", json={"name": name}).status_code == 422


@pytest.mark.parametrize("origin,allowed", [("https://subhasiskalia.online", True), ("https://evil.example", False)])
def test_cors(client, origin, allowed):
    r = client.options("/info", headers={"Origin": origin, "Access-Control-Request-Method": "POST",
                                         "Access-Control-Request-Headers": "content-type"})
    assert (r.headers.get("access-control-allow-origin") == origin) is allowed


def test_rate_limits():
    now = [0.0]
    limiter = RateLimiter(2, 3, clock=lambda: now[0])
    limiter.check("a")
    limiter.check("a")
    with pytest.raises(HTTPException):
        limiter.check("a")          # per-client limit
    limiter.check("b")
    now[0] = 61
    with pytest.raises(HTTPException):
        limiter.check("c")          # daily limit
    now[0] = 86401
    limiter.check("a")

# Shared test setup: separate database, fake AI, real login
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

import ticketpilot.models
from ticketpilot import tasks
from ticketpilot.core.config import settings
from ticketpilot.core.constants import Embedding
from ticketpilot.core.database import get_db
from ticketpilot.main import app
from ticketpilot.models.base import Base
from ticketpilot.repositories import token_repository
from ticketpilot.services import auth_service, embedding_service

engine = create_engine(make_url(settings.database_url).set(database="ticketpilot_test"))
TestSession = sessionmaker(bind=engine)
PASSWORD = "test-password-123"


# Texts on the same topic get the same vector
def fake_vector(content: str) -> list[float]:
    topic = 0 if "vpn" in content.lower() else 1 if "printer" in content.lower() else 2
    vector = [0.0] * Embedding.DIMENSIONS
    vector[topic] = 1.0
    return vector


# No real model, LLM, worker or Redis
@pytest.fixture(autouse=True)
def fakes(monkeypatch):
    monkeypatch.setattr(embedding_service, "embed_ticket", lambda t, d: fake_vector(f"{t} {d}"))
    monkeypatch.setattr(embedding_service, "embed_texts", lambda xs: [fake_vector(x) for x in xs])
    reply = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="fake fix"))])
    llm = SimpleNamespace(chat=SimpleNamespace(
        completions=SimpleNamespace(create=lambda **k: reply)))
    monkeypatch.setattr("ticketpilot.services.suggestion_service.OpenAI", lambda **k: llm)
    monkeypatch.setattr(tasks, "SessionLocal", TestSession)
    monkeypatch.setattr(tasks.embed_ticket, "delay", tasks.embed_ticket)
    monkeypatch.setattr(tasks.process_document, "delay", tasks.process_document)
    blocked = set()
    monkeypatch.setattr(token_repository, "block", lambda jti, seconds: blocked.add(jti))
    monkeypatch.setattr(token_repository, "is_blocked", lambda jti: jti in blocked)


# API client on empty tables
@pytest.fixture
def client():
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    def test_db():
        with TestSession() as db:
            yield db

    app.dependency_overrides[get_db] = test_db
    yield TestClient(app)
    app.dependency_overrides.clear()


# Logs in and returns the Authorization header
@pytest.fixture
def login(client):
    def _login(email, password=PASSWORD):
        response = client.post("/auth/login", json={"email": email, "password": password})
        return {"Authorization": f"Bearer {response.json()['data']['access_token']}"}
    return _login


# Superadmin header
@pytest.fixture
def superadmin(login):
    with TestSession() as db:
        auth_service.create_superadmin(db, "super@test.com", "Super", PASSWORD)
    return login("super@test.com")


# Creates a user through the API and returns their header
@pytest.fixture
def add_user(client, login):
    def _add(creator, email, role, tenant_id=None):
        body = {"email": email, "first_name": "Test", "password": PASSWORD,
                "role": role, "tenant_id": tenant_id}
        response = client.post("/users", json=body, headers=creator)
        assert response.status_code == 201, response.text
        return login(email)
    return _add


# Creates a tenant with its admin and one user
@pytest.fixture
def make_org(client, superadmin, add_user):
    def _make(name):
        response = client.post("/tenants", json={"name": name}, headers=superadmin)
        tenant_id = response.json()["data"]["id"]
        admin = add_user(superadmin, f"admin@{name}.com".lower(), "admin", tenant_id)
        user = add_user(admin, f"user@{name}.com".lower(), "user")
        return SimpleNamespace(id=tenant_id, admin=admin, user=user)
    return _make
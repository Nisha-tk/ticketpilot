# Imports: fake objects, pytest and FastAPI's test client
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

import ticketpilot.models  # registers all tables
from ticketpilot.core.config import settings
from ticketpilot.core.constants import Embedding
from ticketpilot.core.database import get_db
from ticketpilot.main import app
from ticketpilot.models.base import Base
from ticketpilot.services import embedding_service
from ticketpilot import tasks

# Same server as development, but a separate database
engine = create_engine(make_url(settings.database_url).set(database="ticketpilot_test"))
TestSession = sessionmaker(bind=engine)


# Fake vector: texts on the same topic match, different topics don't
def fake_vector(content: str) -> list[float]:
    topic = 0 if "vpn" in content.lower() else 1 if "printer" in content.lower() else 2
    vector = [0.0] * Embedding.DIMENSIONS
    vector[topic] = 1.0
    return vector


# Replaces the embedding model and the LLM in every test
@pytest.fixture(autouse=True)
def fake_ai(monkeypatch):
    monkeypatch.setattr(embedding_service, "embed_ticket", lambda t, d: fake_vector(f"{t} {d}"))
    monkeypatch.setattr(embedding_service, "embed_texts", lambda items: [fake_vector(i) for i in items])
    monkeypatch.setattr(tasks, "SessionLocal", TestSession)
    monkeypatch.setattr(tasks.embed_ticket, "delay", tasks.embed_ticket)
    monkeypatch.setattr(tasks.process_document, "delay", tasks.process_document)

    # Fake LLM that always gives the same reply
    reply = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="fake fix"))])
    completions = SimpleNamespace(create=lambda **kwargs: reply)
    fake_client = SimpleNamespace(chat=SimpleNamespace(completions=completions))
    monkeypatch.setattr(
        "ticketpilot.services.suggestion_service.OpenAI", lambda **kwargs: fake_client
    )


# API client with fresh, empty tables for each test
@pytest.fixture
def client():
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.drop_all(engine)  # test database only
    Base.metadata.create_all(engine)

    # Gives the app a test database session
    def test_db():
        with TestSession() as db:
            yield db

    app.dependency_overrides[get_db] = test_db
    yield TestClient(app)
    app.dependency_overrides.clear()


# Creates a tenant and returns its ID
@pytest.fixture
def tenant_id(client):
    return client.post("/tenants", json={"name": "Acme"}).json()["id"]
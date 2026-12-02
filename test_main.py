import os

import pytest
from fastapi.testclient import TestClient
from pgvector import Vector

import main
from database import database, save_document

client = TestClient(main.app)


@pytest.fixture(autouse=True)
def api_keys(monkeypatch):
    monkeypatch.setenv("ALICE_API_KEY", "alice-test")
    monkeypatch.setenv("BOB_API_KEY", "bob-test")
    monkeypatch.setenv("CHARLIE_API_KEY", "charlie-test")


@pytest.fixture
def test_database(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        os.environ["TEST_DATABASE_URL"]
    )

    monkeypatch.setattr(
        main, "embed",
        lambda text: Vector([1.0] * 1536)
    )

    monkeypatch.setattr(
        main, "generate_answer",
        lambda question, docs: " ".join(docs)
    )

    with database() as conn:
        name = conn.execute(
            "SELECT current_database()"
        ).fetchone()[0]

        if name != "rag_test":
            raise RuntimeError("Incorrect test database")

        conn.execute("TRUNCATE documents")


def create_document(key, content):
    return client.post(
        "/documents",
        headers={"X-API-Key": key},
        json={"content": content}
    )


def query(key):
    return client.post(
        "/query",
        headers={"X-API-Key": key},
        json={"question": "What information is available?"}
    )


def test_missing_api_key():
    response = client.post(
        "/query",
        json={"question": "Hello"}
    )

    assert response.status_code == 401


def test_invalid_api_key():
    assert query("invalid").status_code == 401


def test_authorized_access(test_database):
    response = create_document("alice-test", "Alice document")

    assert response.status_code == 201

    response = query("alice-test")

    assert response.status_code == 200
    assert "Alice document" in response.json()["answer"]


def test_tenant_isolation(test_database):
    create_document("alice-test", "Company A document")

    save_document(
        "company-b",
        "alice",
        "Company B document",
        Vector([1.0] * 1536)
    )

    response = query("alice-test")

    assert "Company A document" in response.json()["answer"]
    assert "Company B document" not in response.json()["answer"]


def test_document_authorization(test_database):
    create_document("alice-test", "Alice document")
    create_document("bob-test", "Bob document")

    response = query("alice-test")

    assert "Alice document" in response.json()["answer"]
    assert "Bob document" not in response.json()["answer"]


def test_sensitive_data_filtering(test_database):
    create_document("alice-test", "Contact alice@example.com")

    response = query("alice-test")

    assert "[REDACTED_EMAIL]" in response.json()["answer"]
    assert "alice@example.com" not in response.json()["answer"]

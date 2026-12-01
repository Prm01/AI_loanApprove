import sys
import uuid
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import config  # noqa: E402
from services import db  # noqa: E402


@pytest.fixture(autouse=True)
def fresh_storage(tmp_path, monkeypatch):
    """Every test gets its own database and letters folder."""
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "loans.db")
    monkeypatch.setattr(config, "LETTERS_DIR", tmp_path / "letters")
    db.reset()
    yield
    db.reset()


@pytest.fixture
def client():
    from fastapi.testclient import TestClient
    import main
    return TestClient(main.app)


@pytest.fixture
def chat(client):
    """Send a list of messages in one session; returns every response."""
    def run(*messages):
        sid = "test-" + uuid.uuid4().hex[:8]
        out = []
        for m in ("",) + messages:
            r = client.post("/chat", json={"message": m, "session_id": sid})
            assert r.status_code == 200, r.text
            out.append(r.json())
        return out
    return run

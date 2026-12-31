import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app

ROOT = Path(__file__).resolve().parent.parent
client = TestClient(app)


@pytest.fixture(autouse=True)
def fake_db(tmp_path, monkeypatch):
    monkeypatch.setattr("core.dbPathConfig.DB_PATH", tmp_path / "db.json")


@pytest.mark.parametrize("name", ["foto.png", "sem_extensao"])
def test_unsupported_file_is_a_client_error(name, tmp_path):
    response = client.post("/document/extract", files={"file": (name, b"x")})
    assert response.status_code == 415
    assert "Extensão não suportada" in response.json()["detail"]
    assert not (tmp_path / "db.json").exists()


@pytest.mark.parametrize("name", ["test.xml", "test2.pdf", "test3.odt"])
def test_sample_files_are_read(name):
    response = client.post("/document/extract", files={"file": (name, (ROOT / name).read_bytes())})
    assert response.status_code == 200
    assert response.json() and None not in response.json().values()


@pytest.mark.parametrize("name, content", [("a.pdf", b"lixo"), ("a.docx", b"lixo"), ("a.odt", b"lixo"), ("a.xml", b"")])
def test_unreadable_file_is_a_client_error(name, content, tmp_path):
    response = client.post("/document/extract", files={"file": (name, content)})
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], str)
    assert not (tmp_path / "db.json").exists()


def test_large_file_is_refused():
    limit = 10 * 1024 * 1024
    assert client.post("/document/extract", files={"file": ("a.xml", b"x" * (limit + 1))}).status_code == 413
    assert client.post("/document/extract", files={"file": ("a.xml", b"x" * limit)}).status_code == 200


def test_concurrent_uploads_are_all_saved(tmp_path):
    def send(_):
        return client.post("/document/extract", files={"file": ("a.xml", b"<NFe></NFe>")}).status_code

    with ThreadPoolExecutor(8) as pool:
        assert set(pool.map(send, range(60))) == {200}
    assert len(json.loads((tmp_path / "db.json").read_text(encoding="utf-8"))["documents"]) == 60


def test_personal_data_is_not_logged(caplog):
    with caplog.at_level("DEBUG"):
        fields = client.post("/document/extract", files={"file": ("a.odt", (ROOT / "test3.odt").read_bytes())}).json()
    assert "crlv_e" in caplog.text
    assert fields["cpf"] not in caplog.text and fields["proprietario"] not in caplog.text


@pytest.mark.parametrize("origin, allowed", [
    ("http://localhost:5500", True),
    ("http://0.0.0.0:5500", True),
    ("http://[::]:5500", True),
    ("http://127.0.0.1:3000", True),
    ("http://localhost:5500.evil.com", False),
    ("https://evil.com", False),
    ("null", False),
])
def test_cors_only_allows_this_machine(origin, allowed):
    response = client.post("/document/extract", files={"file": ("a.png", b"x")}, headers={"Origin": origin})
    assert response.headers.get("access-control-allow-origin") == (origin if allowed else None)


def test_unexpected_error_keeps_cors_headers(monkeypatch):
    def fail(*args, **kwargs):
        raise RuntimeError("bug")
    monkeypatch.setattr("api.routers.ControllerDocument.ExtractDocumentUseCase.execute", fail)
    origin = "http://localhost:5500"
    response = client.post("/document/extract", files={"file": ("a.xml", b"x")}, headers={"Origin": origin})
    assert response.status_code == 500
    assert response.headers["access-control-allow-origin"] == origin
    assert "bug" not in response.text


def test_domain_and_application_do_not_import_infrastructure():
    for layer in ("domain", "application"):
        for file in (ROOT / layer).rglob("*.py"):
            assert "infrastructure" not in file.read_text(encoding="utf-8").replace("infrastructure/readers", ""), file

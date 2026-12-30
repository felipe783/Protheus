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


def test_domain_and_application_do_not_import_infrastructure():
    for layer in ("domain", "application"):
        for file in (ROOT / layer).rglob("*.py"):
            assert "infrastructure" not in file.read_text(encoding="utf-8").replace("infrastructure/readers", ""), file

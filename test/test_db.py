import pytest
from infrastructure.persistence.repository.JsonRepositoryDeps import get_db, save_db
# python -m pytest -v

def test_get_db_file_not_exists(tmp_path, monkeypatch):
    fake_db = tmp_path / "db.json"
    monkeypatch.setattr("core.dbPathConfig.DB_PATH", fake_db)
    result = get_db()
    assert result == {"documents": []}

def test_save_and_get_db(tmp_path, monkeypatch):
    fake_db = tmp_path / "db.json"
    monkeypatch.setattr("core.dbPathConfig.DB_PATH", fake_db)
    data = {
        "documents": [
            {"id": 1, "name": "teste"}
        ]
    }

    save_db(data)
    result = get_db()
    assert result == data

def test_get_db_corrupt_file(tmp_path, monkeypatch):
    fake_db = tmp_path / "db.json"
    fake_db.write_text("isso nao e json", encoding="utf-8")

    monkeypatch.setattr("core.dbPathConfig.DB_PATH", fake_db)

    result = get_db()

    assert result == {"documents": []}
    (backup,) = tmp_path.glob("db.corrompido-*.json")
    assert backup.read_text(encoding="utf-8") == "isso nao e json"

@pytest.mark.parametrize("content", ["[1, 2]", '{"documents": null}', '{"documents": {}}'])
def test_unexpected_format_is_preserved(content, tmp_path, monkeypatch):
    fake_db = tmp_path / "db.json"
    fake_db.write_text(content, encoding="utf-8")
    monkeypatch.setattr("core.dbPathConfig.DB_PATH", fake_db)

    assert get_db() == {"documents": []}
    (backup,) = tmp_path.glob("db.corrompido-*.json")
    assert backup.read_text(encoding="utf-8") == content

def test_failed_write_keeps_the_previous_db(tmp_path, monkeypatch):
    monkeypatch.setattr("core.dbPathConfig.DB_PATH", tmp_path / "db.json")
    save_db({"documents": [1]})

    def disk_full(data, file, **kwargs):
        file.write('{"documents": [')
        raise OSError("disco cheio")
    monkeypatch.setattr("json.dump", disk_full)
    with pytest.raises(OSError):
        save_db({"documents": [1, 2]})

    assert get_db() == {"documents": [1]}
    assert [file.name for file in tmp_path.iterdir()] == ["db.json"]

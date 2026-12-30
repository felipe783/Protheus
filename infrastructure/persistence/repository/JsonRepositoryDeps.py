from __future__ import annotations
import json
import logging
from datetime import datetime
from core import dbPathConfig

def get_db() -> dict:
    # Lido a cada chamada para que o monkeypatch de core.dbPathConfig.DB_PATH funcione
    DB_PATH = dbPathConfig.DB_PATH
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    if not DB_PATH.exists():
        return {"documents": []}
    try:
        with open(DB_PATH, "r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, dict):
            return {"documents": []}
        data.setdefault("documents", [])
        return data
    
    except ValueError: # JSON ou codificação inválidos
        # Sem a cópia, o próximo save_db gravaria por cima de todos os documentos
        backup = DB_PATH.with_name(f"{DB_PATH.stem}.corrompido-{datetime.now():%Y%m%d-%H%M%S-%f}.json")
        DB_PATH.replace(backup)
        logging.error(f"Banco ilegível, preservado em {backup}")
        return {"documents": []}

def save_db(data: dict) -> None:
    DB_PATH = dbPathConfig.DB_PATH
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(DB_PATH, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4, default=str)
    logging.info(f"Salvo com sucesso em {DB_PATH}")

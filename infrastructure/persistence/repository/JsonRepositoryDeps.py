from __future__ import annotations
import json
import logging
import os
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
        if not isinstance(data, dict) or not isinstance(data.setdefault("documents", []), list):
            raise ValueError("formato inesperado")
        return data

    except ValueError: # JSON, codificação ou formato inválidos
        # Sem a cópia, o próximo save_db gravaria por cima de todos os documentos
        backup = DB_PATH.with_name(f"{DB_PATH.stem}.corrompido-{datetime.now():%Y%m%d-%H%M%S-%f}.json")
        DB_PATH.replace(backup)
        logging.error(f"Banco ilegível, preservado em {backup}")
        return {"documents": []}

def save_db(data: dict) -> None:
    DB_PATH = dbPathConfig.DB_PATH
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    # Grava ao lado e troca no fim: uma falha no meio não destrói o banco atual
    temporary = DB_PATH.with_name(f"{DB_PATH.name}.{os.getpid()}.tmp")
    try:
        with open(temporary, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4, default=str)
        os.replace(temporary, DB_PATH)
    finally:
        temporary.unlink(missing_ok=True)
    logging.info(f"Salvo com sucesso em {DB_PATH}")

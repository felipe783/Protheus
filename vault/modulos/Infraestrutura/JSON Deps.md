# Sobre o Arquivo

Este arquivo é responsável por implementar uma camada simples de persistência baseada em arquivo JSON

> [!note] Caminho do banco
> Desde 2026-10-18 o caminho vem de `core/dbPathConfig.py` (`BASE_DIR / "infrastructure" / "db" / "db.json"`, absoluto e baseado em `__file__`), então o banco não depende mais do diretório de execução.
> O módulo faz `from core import dbPathConfig` e lê `dbPathConfig.DB_PATH` **dentro** de cada função. Um `from core.dbPathConfig import DB_PATH` copiaria a referência na importação e o `monkeypatch` dos testes não teria efeito. Era esse o bug: antes havia um `DB_PATH` relativo próprio, e os testes gravavam no `db.json` real.

# Funcionalidade

## Função `get_db`

A função `get_db()` tem como responsabilidade principal garantir o acesso consistente ao banco de dados em formato JSON, primeiramente, ela assegura que o arquivo exista
>caso não exista, ele é criado automaticamente.

Se o arquivo já existir:
- abre o arquivo e realiza o parse do conteúdo em JSON;
- valida se o conteúdo carregado é um `dict` com uma lista em `"documents"`; outro formato é tratado como banco ilegível;
- garante que a chave `"documents"` esteja presente na estrutura retornada, assegurando a consistência do formato esperado pela aplicação.

````python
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
````

> [!note] Banco ilegível (2026-12-30)
> Antes, um `db.json` corrompido era tratado como vazio, e o próximo upload gravava por cima de tudo. Agora o arquivo é renomeado para `db.corrompido-<data>.json`. Outros erros de leitura, como falta de permissão, não são mais escondidos.

## Função `save_db`

A função `save_db(data: dict)` é responsável por persistir os dados no arquivo JSON, ela:
- Garante que o diretório onde o arquivo está localizado existe
>caso não exista, ele é criado automaticamente.
- Em seguida, grava os dados num arquivo temporário ao lado e só então o troca pelo banco (`os.replace`). Desde 2026-12-31, uma falha no meio (ex.: disco cheio) não destrói o banco atual
- Por fim registra `INFO` "Salvo com sucesso em <caminho>" (verificado por `test/test_log.py`)

````python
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
````

---
**Projeto Pai:** [[_Protheus]] · **Módulo:** [[!Modulo Infraestrutura (Protheus)|!Modulo Infraestrutura]]

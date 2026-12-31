# Json Repository

O Arquivo `JsonDocumentRepository` é uma implementação concreta da interface `DocumentRepository`, responsável por persistir e recuperar documentos utilizando um armazenamento baseado em JSON, ele atua como uma camada de infraestrutura, isolando o domínio dos detalhes de persistência em arquivo.
## Responsabilidade

Essa classe tem duas responsabilidades principais:
- salvar documentos no arquivo JSON;
- recuperar todos os documentos armazenados e convertê-los para o modelo de domínio.
### Método `save`

O método `save(self, document)` persiste um documento no “banco” JSON.

````python
    def save(self, document):
        with _save_lock:
            data = get_db()
            data["documents"].append(DocumentEntity.fromDomain(document).__dict__)
            save_db(data)
        return document
````

> [!warning] Um processo só
> O `_save_lock` evita que envios simultâneos percam documentos, mas só dentro de um processo. Não rode o `uvicorn` com `--workers` maior que 1.

### Método `getAll`

Lê todos os registros do JSON e os converte de volta para `Document` via `DocumentEntity.fromJson()` e `toDomain()`.

````python
    def getAll(self) -> list[Document]:
        data = get_db()
        return [
            DocumentEntity.fromJson(item).toDomain()
            for item in data["documents"]
        ]
````

> [!note] Estado atual (2026-10-18)
> A classe **é usada no fluxo**: o [[Controller (Protheus)|Controller]] a injeta no `ExtractDocumentUseCase`, que chama `save`. Os imports foram corrigidos para importar as **classes** (`from domain.interfaces.DocumentRepository import DocumentRepository`, `from infrastructure.persistence.entity.DocumentEntity import DocumentEntity`). Antes, herdar de um módulo quebrava o carregamento com `TypeError: module() takes at most 2 arguments`, confirmado em execução.
> O `__dict__` da entidade grava `type`/`extension` como texto (`"crlv_e"`, `".odt"`), porque os enums herdam de `str`. O formato é o mesmo que o controller gravava antes.

> [!success] Tipos de volta ao ler (2026-12-30)
> `DocumentEntity.fromJson` reconverte `created_in`, `type` e `extension`, que o JSON guarda como texto. Verificado em `test/test_use_case.py`. Nenhuma rota usa `getAll` ainda.

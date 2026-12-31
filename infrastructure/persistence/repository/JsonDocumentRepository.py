from threading import Lock
from domain.models.Document import Document
from domain.interfaces.DocumentRepository import DocumentRepository
from infrastructure.persistence.entity.DocumentEntity import DocumentEntity
from infrastructure.persistence.repository.JsonRepositoryDeps import get_db,save_db

# Ler, acrescentar e gravar é uma operação só. Vale para um processo: não use --workers > 1
_save_lock = Lock()

class JsonDocumentRepository(DocumentRepository):

    def save(self, document):
        with _save_lock:
            data = get_db()
            data["documents"].append(DocumentEntity.fromDomain(document).__dict__)
            save_db(data)
        return document

    def getAll(self) -> list[Document]:
        data = get_db()

        return[
            DocumentEntity.fromJson(item).toDomain()
            for item in data["documents"]
            ]

from application.DocumentExtensionDetector import DocumentExtensionDetector
from application.DocumentTypeDetector import DocumentTypeDetector
from application.DocumentExtractor import DocumentExtractor
from application.input.DocumentInput import DocumentInput
from domain.interfaces.DocumentRepository import DocumentRepository
from domain.interfaces.FileReader import UnreadableFileError
from domain.interfaces.FileReaderFactory import FileReaderFactory
from domain.models.Document import Document
from domain.models.DocumentUUID import DocumentUUID

from datetime import datetime
import tempfile
import os
import logging

class ExtractDocumentUseCase:

    def __init__(self, repository: DocumentRepository, readers: FileReaderFactory):
        self.repository = repository
        self.readers = readers

    def execute(
        self,
        file_content: bytes,
        filename: str
    ) -> dict:

        extension = DocumentExtensionDetector.detect(filename)
        if not file_content:
            raise UnreadableFileError("O arquivo está vazio.")

        # Os readers recebem um caminho, então o upload vira um arquivo temporário
        with tempfile.NamedTemporaryFile(delete=False, suffix=extension.value) as tmp:
            tmp.write(file_content)
            tmp_path = tmp.name

        try:
            reader = self.readers.get(extension)
            content = reader.extract(tmp_path)
        finally: # Apaga o Arquivo Temp
            os.unlink(tmp_path)

        document_type = DocumentTypeDetector.detect(
            content=content,
            extension=extension
        )
        documentInput = DocumentInput(
            created_in=datetime.now(),
            type=document_type,
            extension=extension
        )
        extracted_data = DocumentExtractor.extract(
            content=content,
            document_type=documentInput.type
        )

        document = Document(
            id=DocumentUUID.generate(),
            created_in=documentInput.created_in,
            description=extracted_data,
            type=documentInput.type,
            extension=documentInput.extension
        )
        self.repository.save(document)
        # Os campos extraídos têm dados pessoais (CPF, nomes) e não vão para o log
        logging.info(f"Documento {document.id.uuid}: tipo {document.type.value}, extensão {extension.value}")

        return extracted_data

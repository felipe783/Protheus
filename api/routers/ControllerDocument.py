from application.DocumentExtensionDetector import UnsupportedExtensionError
from application.ExtractDocumentUseCase import ExtractDocumentUseCase
from infrastructure.persistence.repository.JsonDocumentRepository import JsonDocumentRepository
from infrastructure.readers.FileReaderFactory import FileReaderFactory
import core.Logs.LogUploadConfig  # noqa: F401 - o import executa o logging.basicConfig
from fastapi import APIRouter, HTTPException, UploadFile, File

documentController = APIRouter(
    prefix="/document",
    tags=["document"]
)

@documentController.post("/extract")
async def extract_document(file: UploadFile = File(...)):

    content = await file.read()
    # A API escolhe as implementações; a application só conhece as interfaces
    useCase = ExtractDocumentUseCase(JsonDocumentRepository(), FileReaderFactory())
    try:
        return useCase.execute(file_content=content, filename=file.filename)
    except UnsupportedExtensionError as error:
        raise HTTPException(status_code=415, detail=str(error)) from error

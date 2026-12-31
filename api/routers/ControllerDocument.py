from application.DocumentExtensionDetector import UnsupportedExtensionError
from application.ExtractDocumentUseCase import ExtractDocumentUseCase
from domain.interfaces.FileReader import UnreadableFileError
from infrastructure.persistence.repository.JsonDocumentRepository import JsonDocumentRepository
from infrastructure.readers.FileReaderFactory import FileReaderFactory
import core.Logs.LogUploadConfig  # noqa: F401 - o import executa o logging.basicConfig
from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.concurrency import run_in_threadpool

MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # o FrontEnd/script.js valida o mesmo limite

documentController = APIRouter(
    prefix="/document",
    tags=["document"]
)

@documentController.post("/extract")
async def extract_document(file: UploadFile = File(...)):

    if file.size > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="O arquivo passa do limite de 10 MB.")

    content = await file.read()
    # A API escolhe as implementações; a application só conhece as interfaces
    useCase = ExtractDocumentUseCase(JsonDocumentRepository(), FileReaderFactory())
    try:
        # Leitura e Regex são bloqueantes: no event loop, parariam as outras requisições
        return await run_in_threadpool(useCase.execute, file_content=content, filename=file.filename)
    except UnsupportedExtensionError as error:
        raise HTTPException(status_code=415, detail=str(error)) from error
    except UnreadableFileError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

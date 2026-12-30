from typing import Protocol

from domain.interfaces.FileReader import FileReader
from domain.models.DocumentExtension import documentExtension


class FileReaderFactory(Protocol):
    """Escolhe o reader de uma extensão. A implementação fica em infrastructure/readers."""

    def get(self, extension: documentExtension) -> FileReader:
        ...

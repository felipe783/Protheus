from abc import ABC, abstractmethod

class UnreadableFileError(ValueError):
    """O arquivo tem uma extensão aceita, mas o conteúdo não pode ser lido."""

class FileReader(ABC):

    @abstractmethod
    def extract(self, path: str) -> str:
        """Devolve o texto do arquivo ou levanta UnreadableFileError."""

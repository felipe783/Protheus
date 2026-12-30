from pathlib import Path
from domain.models.DocumentExtension import documentExtension


class UnsupportedExtensionError(ValueError):
    """O arquivo enviado não tem um reader correspondente."""


class DocumentExtensionDetector:
    @staticmethod
    def detect(filename: str) -> documentExtension:
        extension = Path(filename).suffix.lower()

        # O enum tem DESCONHECIDO = "", então um arquivo sem extensão passaria daqui
        if not extension or extension not in documentExtension._value2member_map_:
            raise UnsupportedExtensionError(
                f"Extensão não suportada: {extension or 'arquivo sem extensão'}"
            )
        return documentExtension(extension)

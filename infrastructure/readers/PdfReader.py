from pypdf import PdfReader as PyPdfReader
from pypdf.errors import DependencyError, FileNotDecryptedError
from domain.interfaces.FileReader import FileReader, UnreadableFileError

class PdfReader(FileReader):
    def extract(self, path: str) -> str:
        try:
            reader = PyPdfReader(path)
            text = []
            for page in reader.pages:
                page_text = page.extract_text()

                if page_text:
                    text.append(page_text)
            return "\n".join(text)
        except (FileNotDecryptedError, DependencyError) as error: # AES exige a cryptography
            raise UnreadableFileError("O PDF é protegido por senha ou criptografia.") from error
        except Exception as error: # um PDF malformado levanta vários tipos além de PyPdfError
            raise UnreadableFileError("O arquivo PDF está corrompido ou não é um PDF.") from error

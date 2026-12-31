from docx import Document as DocxDocument
from docx.table import Table
from domain.interfaces.FileReader import FileReader, UnreadableFileError
from infrastructure.readers.ZipXml import check_zip_xml

class DocxReader(FileReader):

    def extract(self, path: str) -> str:
        try:
            check_zip_xml(path, "word/document.xml")
            doc = DocxDocument(path)
            lines = []
            for section in doc.sections:
                if not section.header.is_linked_to_previous:
                    lines += self._lines(section.header)
            return "\n".join(lines + self._lines(doc))
        except UnreadableFileError:
            raise
        except Exception as error: # KeyError, BadZipFile, zlib.error, XMLSyntaxError...
            raise UnreadableFileError("O arquivo DOCX está corrompido ou não é um DOCX.") from error

    def _lines(self, container) -> list[str]:
        lines = []
        for block in container.iter_inner_content():
            if not isinstance(block, Table):
                lines.append(block.text)
                continue
            seen = set() # células mescladas aparecem repetidas em row.cells
            for row in block.rows:
                for cell in row.cells:
                    if cell._tc not in seen:
                        seen.add(cell._tc)
                        lines += self._lines(cell)
        return lines

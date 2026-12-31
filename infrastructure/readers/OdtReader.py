from odf import teletype
from odf.namespaces import TEXTNS
from odf.opendocument import load
from domain.interfaces.FileReader import FileReader, UnreadableFileError
from infrastructure.readers.ZipXml import check_zip_xml

PARAGRAPHS = {(TEXTNS, "p"), (TEXTNS, "h")}

class OdtReader(FileReader):

    def extract(self, path: str) -> str:
        try:
            check_zip_xml(path, "content.xml")
            # Parágrafos e títulos, na ordem do documento
            lines = []
            pending = [load(path).topnode]
            while pending:
                node = pending.pop()
                if getattr(node, "qname", None) in PARAGRAPHS:
                    lines.append(teletype.extractText(node))
                pending.extend(reversed(node.childNodes))
            return "\n".join(lines)
        except UnreadableFileError:
            raise
        except Exception as error: # KeyError, BadZipFile, zlib.error, ParseError...
            raise UnreadableFileError("O arquivo ODT está corrompido ou não é um ODT.") from error

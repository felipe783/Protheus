import zipfile
import xml.etree.ElementTree as ElementTree
from domain.interfaces.FileReader import UnreadableFileError

MAX_XML_BYTES = 20 * 1024 * 1024

def check_zip_xml(path: str, main_xml: str) -> None:
    """DOCX e ODT são ZIPs: um arquivo de poucos KB pode virar centenas de MB na memória."""
    with zipfile.ZipFile(path) as package:
        size = sum(item.file_size for item in package.infolist() if item.filename.endswith(".xml"))
        if size > MAX_XML_BYTES:
            raise UnreadableFileError("O conteúdo do documento é grande demais para ser processado.")
        # A odfpy ignora XML ausente ou quebrado e devolveria texto parcial
        ElementTree.fromstring(package.read(main_xml))

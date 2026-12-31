from pathlib import Path
from domain.interfaces.FileReader import FileReader

class XmlReader(FileReader):

    def extract(self, path: str) -> str:
        raw = Path(path).read_bytes()

        if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
            return raw.decode("utf-16", errors="ignore")
        if raw.startswith(b"<\x00"):
            return raw.decode("utf-16-le", errors="ignore")
        if raw.startswith(b"\x00<"):
            return raw.decode("utf-16-be", errors="ignore")
        try:
            return raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            return raw.decode("latin-1")

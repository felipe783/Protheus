O Arquivo `XmlReader` é uma implementação concreta da interface `FileReader`, responsável por extrair texto de arquivos `.xml` 
# Responsabilidade

O objetivo deste arquivo é:
- abrir um arquivo `.xml`
- ler todo o conteúdo textual
# Funcionalidade

- Lê os bytes e decide a codificação: UTF-16 (com ou sem BOM), UTF-8 (com ou sem BOM) e, se falhar, Latin-1
- Não interpreta a estrutura do XML e nunca recusa um arquivo malformado

````python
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
````

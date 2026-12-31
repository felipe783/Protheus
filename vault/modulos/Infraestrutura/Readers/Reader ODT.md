O Arquivo `OdtReader` é uma implementação concreta da interface `FileReader`, responsável por extrair texto de arquivos `.odt` (LibreOffice Writer/ Apache OpenOffice Writer).
# Responsabilidade

O objetivo deste arquivo é:
- abrir um arquivo `.odt`
- ler todo o conteúdo textual
# Funcionalidade

- `check_zip_xml` (`infrastructure/readers/ZipXml.py`) confere o ZIP antes de abrir. Sem isso, a `odfpy` ignora um `content.xml` quebrado e devolve texto parcial
- `load(path)` abre o arquivo, e o laço percorre a árvore em busca de parágrafos (`text:p`) e **títulos** (`text:h`), na ordem do documento
- `teletype.extractText(node)` extrai o texto puro, sem marcações
- Qualquer falha das bibliotecas vira `UnreadableFileError`

````python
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
````

O Arquivo `DocxReader` é uma implementação concreta da interface `FileReader`, responsável por extrair texto de arquivos `.docx` (Microsoft Word).
##  Responsabilidade

O objetivo deste arquivo é:
- abrir um arquivo `.docx`
- ler todo o conteúdo textual
# Funcionalidade

- `check_zip_xml` (`infrastructure/readers/ZipXml.py`) confere o ZIP antes de abrir: XML interno presente, válido e com até 20 MB descompactado
- `iter_inner_content()` devolve parágrafos e **tabelas** na ordem do documento; cada célula vira uma ou mais linhas, e células mescladas contam uma vez
- O cabeçalho de cada seção vem antes do corpo
- Qualquer falha das bibliotecas vira `UnreadableFileError`

````python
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
````

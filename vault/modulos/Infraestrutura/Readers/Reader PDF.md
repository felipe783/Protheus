O Arquivo `PdfReader` é uma implementação concreta da interface `FileReader`, responsável por extrair texto de arquivos `.pdf` 
# Responsabilidade

O objetivo deste arquivo é:
- abrir um arquivo `.pdf`
- ler todo o conteúdo textual
# Funcionalidade

- `PyPdfReader(path)` abre o arquivo `.pdf` e retorna um objeto `reader`, dando acesso às páginas do documento
- `reader.pages` retorna a lista de páginas do PDF, na ordem original
- `page.extract_text()` extrai o texto puro de cada página; pode retornar `None` ou string vazia quando a página não tem texto extraível (ex.: página escaneada como imagem)
- o `if page_text` filtra páginas sem texto, evitando entradas vazias/`None` na lista
- `"\n".join(text)` junta o texto das páginas válidas em uma única string, separando por quebra de linha

- Um PDF corrompido ou com senha vira `UnreadableFileError`. A criptografia AES exigiria o pacote `cryptography`, que não é dependência do projeto

````python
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
````

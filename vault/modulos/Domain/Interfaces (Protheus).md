# Sobre o Arquivo

Esse Arquivo define uma **classe abstrata**,o objetivo é garantir que qualquer classe responsável por ler um arquivo implemente o método `extract`.

# Funcionalidade

Primeiramente é criada a classe `FileReader`, que herda de `ABC` (_Abstract Base Class_), tornando-a uma classe abstrata. 
- Nela é declarado o método abstrato `extract`, que recebe o caminho do arquivo (`path: str`) e deve retornar uma `string` contendo o conteúdo extraído
- As classes concretas ficam em `infrastructure/readers/` e implementam o `extract` de cada formato.
- Um conteúdo que não pode ser lido vira `UnreadableFileError`, definida no mesmo arquivo. O controller a converte em `422` sem conhecer as exceções de cada biblioteca.
- Caso alguma classe herde de `FileReader` e não implemente o método `extract`, o Python impedirá sua instanciação

````python
class UnreadableFileError(ValueError):
    """O arquivo tem uma extensão aceita, mas o conteúdo não pode ser lido."""

class FileReader(ABC):

    @abstractmethod
    def extract(self, path: str) -> str:
        """Devolve o texto do arquivo ou levanta UnreadableFileError."""
````

# Outras interfaces

- `DocumentRepository`: contrato com `save(document)`. Implementado por [[JSON Repository]].
- `DocumentExtractor` (interface): `extract(self, content) -> dict`. **Não é implementada** pelo `DocumentExtractor` da camada Application, que é uma classe com método estático e assinatura diferente (`extract(content, document_type)`).

# Sobre os Arquivos

# Document Extractor

Responsabilidade:
- Esse arquivo implementa uma classe responsável por **extrair informações de um documento utilizando [Regex](https://regexr.com/).**
# Funcionalidades:

## Criação da Class e Def Extract

Primeiro é definida a classe `DocumentExtractor`, e o método `extract` é marcado como `@staticmethod`, permitindo que seja chamado sem instanciar a classe.
- O método recebe `content` (texto extraído do documento) e `document_type`, definido pelo [[Extrator e Detector#Document Detector|DocumentTypeDetector]]. O retorno é um `dict`.
- Os [[Patterns (Protheus)|Patterns]] são carregados conforme o tipo do documento. Se não houver padrões, retorna um `dict` vazio.
- O conteúdo é pré-processado: vai para maiúsculas, sem espaços repetidos e sem linhas vazias. O `.xml` da NF-e mantém a formatação original, porque as tags diferenciam maiúsculas.
- Um grupo capturado vazio vira `None`.

````python
class DocumentExtractor:

    @staticmethod
    def extract(content: str, document_type: documentType) -> dict:
        patterns = DOCUMENT_PATTERNS.get(document_type)
        if not patterns:
            return {}
        if document_type != documentType.DANFE_XML: #NFE Pq ela é especial(.xml)
            # Sem espaços repetidos: além de simplificar os padrões, evita que os \s* fiquem lentos
            lines = (" ".join(line.split()) for line in content.upper().splitlines())
            content = "\n".join(line for line in lines if line)
````

## Criando o Resultado do Regex

Primeiro são definidas as `flags` do [Regex](https://regexr.com/), permitindo `.` incluir quebras de linha (`re.DOTALL`) e `^`/`$` funcionarem por linha (`re.MULTILINE`).
- Depois, para cada [[Patterns (Protheus)|Pattern]], é buscada a primeira ocorrência no texto e retornado o primeiro grupo capturado do [Regex](https://regexr.com/).
- Em seguida, o valor é limpo (remoção de ruídos/caracteres indesejados) e salvo em um `dict`, que será retornado no final.
````python
        result = {}
        flags = re.DOTALL | re.MULTILINE
        for field, pattern in patterns.items():
            match = re.search(pattern, content, flags)
            value = re.sub(r"\s+", " ", match.group(1)).strip() if match else None
            result[field] = value or None

        return result
````
# Document Detector

Responsabilidade:
 - Identificar automaticamente o tipo de documento com base no conteúdo do arquivo e sua extensão.
# Funcionalidades:

## Class e o Método "Detect" 

Primeiro o método é definido como `@staticmethod`,ele recebe os parâmetros `content` e `extension`, e retorna um `documentType`.
- Para `.xml`, basta uma tag de NF-e: `<NFe` ou `<infNFe` com atributos. O CT-e também tem `<infNFe>`, mas sem atributos, e por isso não é confundido.
- Para os demais, `normalize` passa o texto para minúsculas, sem acentos e com espaços simples.

## Classificação por palavras

Cada [[KeyWords (Protheus)|KeyWord]] encontrada vale um ponto para o tipo dela. A busca é por **palavra inteira**, com plural opcional.
- Vence o tipo com mais pontos, desde que tenha **pelo menos 3** e não haja **empate**. Fora disso, o tipo é `DESCONHECIDO`.

````python
def normalize(text: str) -> str:
    """Minúsculas, sem acentos, com espaços simples e sem espaços em volta da barra."""
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(char for char in text if not unicodedata.combining(char))
    return " ".join(text.replace("/", " / ").split()).replace(" / ", "/")

# Palavra inteira, com plural opcional: "cor" não pode casar dentro de "acordo"
KEY_WORD_PATTERNS = {
    doc_type: [re.compile(rf"(?<!\w){re.escape(normalize(keyword))}s?(?!\w)") for keyword in keywords]
    for doc_type, keywords in KEY_WORDS.items()
}

class DocumentTypeDetector:

    @staticmethod
    def detect(
        content: str,
        extension: documentExtension
    ) -> documentType:

        if extension == documentExtension.XML:
            # O CT-e também tem <infNFe>, mas sem atributos
            if re.search(r"<nfe[\s>]|<infnfe\s", content, re.IGNORECASE):
                return documentType.DANFE_XML

            return documentType.DESCONHECIDO

        content = normalize(content)
        scores = {
            doc_type: sum(1 for pattern in patterns if pattern.search(content))
            for doc_type, patterns in KEY_WORD_PATTERNS.items()
        }

        best_score = max(scores.values())
        best_matches = [doc_type for doc_type, score in scores.items() if score == best_score]
        if best_score < 3 or len(best_matches) > 1: # empate não identifica o tipo
            return documentType.DESCONHECIDO

        return best_matches[0]
````

> [!note] Revisado em 2026-12-31 (verificado em `test/test_detector_extractor.py`)
> Antes a busca era por trecho: "cor" casava em "a**cor**do", "porte" em "transporte", palavras com acento de laudo e contrato não contavam, e um empate dava o primeiro tipo da lista.

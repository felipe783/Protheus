import re
import unicodedata
from core.DocumentKeyWords import KEY_WORDS
from domain.models.DocumentType import documentType
from domain.models.DocumentExtension import documentExtension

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

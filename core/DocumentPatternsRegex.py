from domain.models.DocumentType import documentType

# Fora do XML, o texto chega em maiúsculas, sem espaços repetidos e sem linhas vazias.
# Trechos livres têm tamanho máximo: sem ele, um rótulo repetido muitas vezes trava a API.

NFE_PATTERNS = {
    "chave_acesso": r"(?:<chNFe>|\bId=[\"']NFe)([A-Z0-9]{44})",
    "numero_nota": r"<nNF>(\d+)</nNF>",
    "serie": r"<serie>(\d+)</serie>",
    "cnpj_emitente": r"<emit>\s*<CNPJ>([A-Z0-9]{12}\d{2})</CNPJ>",
    "valor_total": r"<vNF>([\d.]+)</vNF>",
}

CNPJ_PATTERNS = {
    "cnpj": r"NÚMERO\s*DE\s*INSCRIÇÃO\s*([A-Z0-9]{2}\.?[A-Z0-9]{3}\.?[A-Z0-9]{3}/?[A-Z0-9]{4}-?\d{2})",
    "razao_social": r"NOME\s*EMPRESARIAL\s*([\s\S]{0,300}?)\s*TÍTULO\s*DO\s*ESTABELECIMENTO",
    "nome_fantasia": r"TÍTULO\s*DO\s*ESTABELECIMENTO[^\n]{0,200}\n([\s\S]{0,300}?)\s*^PORTE\b",
    "data_criacao": r"DATA\s*DE\s*ABERTURA\s*([\d]{2}/[\d]{2}/[\d]{4})", 
    "situacao": r"SITUAÇÃO\s*CADASTRAL\s*(ATIVA|BAIXADA|SUSPENSA|INAPTA|NULA)", 
    "nome_socio": r"^([^\n\r]+)\s+SÓCIO-ADMINISTRADOR",
}

CRLV_PATTERNS = {
    "placa": r"PLACA\s*:?\s*([A-Z]{3}\d[A-Z0-9]\d{2})",
    "renavam": r"RENAVAM\s*:?\s*(\d{11})",
    "chassi": r"CHASSI\s*:?\s*([A-HJ-NPR-Z0-9]{17})",
    "marca_modelo": r"MARCA/?MODELO\s*:?\s*([\s\S]{0,200}?)\s*\bANO\b",
    "ano_fabricacao": r"ANO\s*FABRICAÇÃO/?MODELO\s*:?\s*(\d{4})/\d{4}",
    "ano_modelo": r"ANO\s*FABRICAÇÃO/?MODELO\s*:?\s*\d{4}/(\d{4})",
    "combustivel": r"COMBUSTÍVEL\s*:?\s*([^\n\r]+)",
    "cor": r"\bCOR\b(?:\s*PREDOMINANTE)?\s*:?\s*([^\n\r]+)",
    "categoria": r"CATEGORIA\s*:?\s*([^\n\r]+)",
    "proprietario": r"PROPRIETÁRIO\s*:?\s*([^\n\r]+)",
    "cpf": r"CPF\s*:?\s*([\d.-]{11,14})",
    "municipio": r"MUNICÍPIO\s*:?\s*([^\n\r]+)",
    "licenciamento": r"(?:EXERCÍCIO\s*DO\s*)?LICENCIAMENTO\s*:?\s*(\d{4})",
}

DOCUMENT_PATTERNS = {
    documentType.DANFE_XML: NFE_PATTERNS,
    documentType.CARTAO_CNPJ: CNPJ_PATTERNS,
    documentType.CRLV_E: CRLV_PATTERNS,
}
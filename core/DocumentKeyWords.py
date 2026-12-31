from domain.models.DocumentType import documentType

# Só termos característicos do documento. Palavras comuns (CPF, MUNICÍPIO, CEP, COR...)
# aparecem em contratos e notas e geravam classificação errada.
KEY_WORDS: dict[documentType, list[str]] = {
    documentType.CRLV_E: [
        "CRLV-e",
        "CERTIFICADO DE REGISTRO E LICENCIAMENTO DE VEÍCULO",
        "PLACA",
        "RENAVAM",
        "CHASSI",
        "MARCA/MODELO",
        "ANO FABRICAÇÃO",
        "ANO MODELO",
        "COMBUSTÍVEL",
    ],
    documentType.CARTAO_CNPJ: [
        "NÚMERO DE INSCRIÇÃO",
        "DATA DE ABERTURA",
        "NOME EMPRESARIAL",
        "TÍTULO DO ESTABELECIMENTO",
        "ATIVIDADE ECONÔMICA PRINCIPAL",
        "ATIVIDADES ECONÔMICAS SECUNDÁRIAS",
        "NATUREZA JURÍDICA",
        "BAIRRO/DISTRITO",
        "ENDEREÇO ELETRÔNICO",
        "SITUAÇÃO CADASTRAL",
        "DATA DA SITUAÇÃO CADASTRAL",
        "SITUAÇÃO ESPECIAL",
        "QUADRO DE SÓCIOS E ADMINISTRADORES",
        "NOME / RAZÃO SOCIAL",
    ],
    documentType.DANFE_XML: [
        "danfe", 
        "nota fiscal eletronica",
        "nfe", 
        "chave de acesso",
        "protocolo de autorizacao", 
        "documento auxiliar da nota fiscal",
    ],
    documentType.LAUDO: [
        "laudo", 
        "laboratorio", 
        "analise laboratorial", 
        "resultado de exame", 
        "amostra",
    ],
    documentType.CONTRATO: [
        "contrato", 
        "contratante", 
        "contratada", 
        "clausula", 
        "rescisao", 
        "multa",
        "partes contratantes",
    ],
}

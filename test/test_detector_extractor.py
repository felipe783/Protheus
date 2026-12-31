import time

import pytest

from application.DocumentExtractor import DocumentExtractor
from application.DocumentTypeDetector import DocumentTypeDetector
from domain.models.DocumentExtension import documentExtension
from domain.models.DocumentType import documentType

CRLV = """PLACA: ABC1D23
RENAVAM: 12345678901
CHASSI: 9BWZZZ377VT004251
MARCA/MODELO: {modelo}
ANO FABRICAÇÃO/MODELO: 2020/2021
PROPRIETÁRIO: MARIA CORDEIRO
COR: AZUL
COMBUSTÍVEL: FLEX"""

CNPJ = """NÚMERO DE INSCRIÇÃO
{cnpj}
DATA DE ABERTURA
01/02/2020
NOME EMPRESARIAL
SILVA LTDA
TÍTULO DO ESTABELECIMENTO (NOME DE FANTASIA)
{fantasia}
PORTE
ME
SITUAÇÃO CADASTRAL
ATIVA"""


@pytest.mark.parametrize("text, expected", [
    (CRLV.format(modelo="FIAT/UNO"), documentType.CRLV_E),
    (CNPJ.format(cnpj="12.345.678/0001-95", fantasia="SILVA").replace(" ", "\t"), documentType.CARTAO_CNPJ),
    ("LAUDO do Laboratório: análise laboratorial da amostra", documentType.LAUDO),
    ("Contrato. O contratante e a contratada. CPF, CEP, município, UF, número, telefone. "
     "Cláusulas de rescisão e multa.", documentType.CONTRATO),
    ("Contrato de locação de veículo. Contratante, contratada, cláusula, rescisão, multa. "
     "Placa, Renavam, chassi, cor, município, CPF.", documentType.CONTRATO),
    ("DANFE Documento Auxiliar da Nota Fiscal Eletrônica. Chave de acesso. Protocolo de autorização. "
     "Município, UF, CEP, CNPJ/CPF, placa do veículo", documentType.DANFE_XML),
    ("Em recordação ao acordo, o município definiu a categoria", documentType.DESCONHECIDO),
    ("O número de turistas no país cresceu; o transporte no município", documentType.DESCONHECIDO),
    ("placa renavam chassi laudo laboratório amostra", documentType.DESCONHECIDO),  # empate
])
def test_type_from_text(text, expected):
    assert DocumentTypeDetector.detect(text, documentExtension.PDF) is expected


@pytest.mark.parametrize("xml, expected", [
    ('<NFe xmlns="x"><infNFe Id="NFe1">', documentType.DANFE_XML),
    ("<CTe><infCte><infDoc><infNFe><chave>1</chave></infNFe>", documentType.DESCONHECIDO),
])
def test_type_from_xml(xml, expected):
    assert DocumentTypeDetector.detect(xml, documentExtension.XML) is expected


@pytest.mark.parametrize("modelo", ["TOYOTA/COROLLA XEI", "FIAT/TITANO"])
def test_crlv_labels_inside_other_words(modelo):
    result = DocumentExtractor.extract(CRLV.format(modelo=modelo), documentType.CRLV_E)
    assert result["marca_modelo"] == modelo
    assert result["cor"] == "AZUL"


@pytest.mark.parametrize("cnpj, fantasia", [
    ("12.345.678/0001-95", "SILVA TRANSPORTES"),
    ("12.ABC.345/01DE-35", "********"),
])
def test_cnpj_fields(cnpj, fantasia):
    result = DocumentExtractor.extract(CNPJ.format(cnpj=cnpj, fantasia=fantasia), documentType.CARTAO_CNPJ)
    assert result["cnpj"] == cnpj
    assert result["nome_fantasia"] == fantasia
    assert result["razao_social"] == "SILVA LTDA"


@pytest.mark.parametrize("issuer, expected", [
    ("<CPF>12345678901</CPF>", None),
    ("<CNPJ>12ABC34501DE35</CNPJ>", "12ABC34501DE35"),
])
def test_nfe_issuer_is_never_the_recipient(issuer, expected):
    key = "1" * 44
    xml = f'<NFe><infNFe Id="NFe{key}"><emit>{issuer}</emit><dest><CNPJ>99999999000191</CNPJ></dest></infNFe></NFe>'
    result = DocumentExtractor.extract(xml, documentType.DANFE_XML)
    assert result["cnpj_emitente"] == expected
    assert result["chave_acesso"] == key


@pytest.mark.parametrize("text, doc_type", [
    ("MARCA/MODELO" + " " * 100_000, documentType.CRLV_E),
    ("MARCA/MODELO " * 20_000, documentType.CRLV_E),
    ("NOME EMPRESARIAL" + " " * 100_000, documentType.CARTAO_CNPJ),
    ("NOME EMPRESARIAL " * 20_000, documentType.CARTAO_CNPJ),
    ("TÍTULO DO ESTABELECIMENTO " * 20_000 + "\n", documentType.CARTAO_CNPJ),
    ("A" * 100_000, documentType.CARTAO_CNPJ),
    ("<emit>" * 50_000, documentType.DANFE_XML),
])
def test_hostile_text_does_not_hang(text, doc_type):
    start = time.perf_counter()
    DocumentExtractor.extract(text, doc_type)
    assert time.perf_counter() - start < 2

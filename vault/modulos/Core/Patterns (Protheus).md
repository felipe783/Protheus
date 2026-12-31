# Sobre o Arquivo

O arquivo "Patterns" tem como responsabilidade centralizar todos os padrões de extração de dados dos documentos suportados pelo sistema.
- Cada tipo de [Regex](https://regexr.com/) é separado por cada documento(crlv,nfe,cartão cnpj)
- E centraliza tudo em uma ``única Dict`` chamada de ``DOCUMENT_PATTERNS`` ,funcionando como um catalogo onde a chave é o [[Document Type e Extension#Document Type|DocumentType]]

````python
NFE_PATTERNS = {
    "chave_acesso": r"(?:<chNFe>|\bId=[\"']NFe)([A-Z0-9]{44})",
    "numero_nota": r"<nNF>(\d+)</nNF>",
	...
}
CNPJ_PATTERNS = {
    "cnpj": r"NÚMERO\s*DE\s*INSCRIÇÃO\s*([A-Z0-9]{2}\.?[A-Z0-9]{3}\.?[A-Z0-9]{3}/?[A-Z0-9]{4}-?\d{2})",
    "nome_fantasia": r"TÍTULO\s*DO\s*ESTABELECIMENTO[^\n]{0,200}\n([\s\S]{0,300}?)\s*^PORTE\b",
    ...
}
CRLV_PATTERNS = {
    "placa": r"PLACA\s*:?\s*([A-Z]{3}\d[A-Z0-9]\d{2})",
    "renavam": r"RENAVAM\s*:?\s*(\d{11})",
    ...
}
DOCUMENT_PATTERNS = {
    documentType.DANFE_XML: NFE_PATTERNS,
    documentType.CARTAO_CNPJ: CNPJ_PATTERNS,
    documentType.CRLV_E: CRLV_PATTERNS,

}
````

> [!warning] Ao escrever um padrão (2026-12-31)
> - Dê tamanho máximo aos trechos livres (`[\s\S]{0,300}?`, e não `*?`). Sem limite, um arquivo de menos de 1 KB travava a API por vários segundos.
> - Use `\b` ou `^` em rótulos curtos: `COR` casava em "COROLLA" e `ANO` em "TITANO".
> - O texto chega em maiúsculas, com espaços simples e sem linhas vazias (menos no XML).
> - No XML, o CNPJ do emitente precisa vir logo depois de `<emit>`: com um trecho livre no meio, um emitente com CPF devolvia o CNPJ do destinatário.

> [!warning] Tipos sem padrões
> `LAUDO` e `CONTRATO` não estão em `DOCUMENT_PATTERNS`. Eles podem ser classificados (têm [[KeyWords (Protheus)|KeyWords]]), mas o `DocumentExtractor` retorna `{}` para eles.

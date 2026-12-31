# Protheus — Extração e Classificação de Documentos

API em **FastAPI** que recebe um documento (`.pdf`, `.xml`, `.docx` ou `.odt`), extrai o texto e o classifica por palavras-chave como **CRLV-e**, **Cartão CNPJ** ou **NF-e/DANFE**. Depois extrai os campos com **expressões regulares**. O resultado volta na resposta HTTP e também é salvo num arquivo JSON local.

O código segue **Clean Architecture + DDD**:

| Camada | Pasta | Papel |
|---|---|---|
| API | `api/` | aplicação FastAPI, CORS e rota `POST /document/extract` |
| Application | `application/` | detecção de extensão e de tipo, extração por Regex, DTOs |
| Domain | `domain/` | enums `documentType`/`documentExtension`, entidade `Document`, interfaces |
| Infrastructure | `infrastructure/` | `FileReaderFactory`, readers por formato (pypdf, python-docx, odfpy, XML) e persistência JSON |
| Core | `core/` | palavras-chave, padrões Regex, log e caminhos |
| Frontend | `FrontEnd/` | página HTML/JS estática para enviar arquivos |

Fluxo: **upload → reader da extensão → texto → classificação por palavras-chave → Regex do tipo → `dict` de campos → `infrastructure/db/db.json`**.

## Pré-requisitos

- Python 3.12 (com `.venv` na raiz)
- Nenhum serviço externo: a persistência é um arquivo JSON

## Configuração local

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

> O `requirements.txt` traz `fastapi`, `uvicorn`, `python-multipart`, `python-docx`, `odfpy` e `pypdf`, além de `pytest` e `httpx` para os testes.

Não há variáveis de ambiente. O banco (`infrastructure/db/db.json`) e o log (`infrastructure/logs/uploads_logs.log`) ficam sempre dentro do projeto, mas fora do Git. Mesmo assim, rode tudo **a partir da raiz do repositório**, porque os imports são absolutos.

## Execução

```powershell
# API — documentação interativa em http://127.0.0.1:8000/docs
python -m uvicorn api.main:app --reload

# Frontend — em outro terminal, abre em http://localhost:5500
cd FrontEnd
python -m http.server 5500
```

O CORS da API libera qualquer porta da própria máquina (`localhost`, `127.0.0.1`, `0.0.0.0`, `[::]`). Abrir o `index.html` direto do disco (`file://`) não funciona.

## Uso da API

```bash
curl -F "file=@test2.pdf" http://127.0.0.1:8000/document/extract
```

- **Requisição:** `multipart/form-data` com o arquivo no campo `file`.
- **Resposta:** um objeto com os campos extraídos do tipo detectado (ex.: `chave_acesso`, `numero_nota` para NF-e; `cnpj`, `nome_fantasia` para Cartão CNPJ; `placa`, `renavam` para CRLV-e). Campos não encontrados vêm como `null`.
- **Tipos sem padrões:** um tipo sem padrões Regex (laudo, contrato) ou não reconhecido (`desconhecido`) retorna `{}`.
- **Erros** (motivo em `detail`): `413` acima de 10 MB, `415` para extensão não suportada, `422` para arquivo vazio, corrompido ou com senha.
- **Arquivos de exemplo:** `test.xml`, `test2.pdf` e `test3.odt`, na raiz, todos fictícios.

## Testes

```powershell
pip install pytest
python -m pytest -v
```

Os testes ficam em `test/` e cobrem os readers, a classificação, as Regex, a persistência JSON, o log, o caso de uso e a rota da API.

## Solução de problemas

| Sintoma | Causa provável |
|---|---|
| `ModuleNotFoundError: No module named 'api'` / `'domain'` | O Uvicorn foi iniciado fora da raiz do repositório |
| Erro de CORS no navegador | A página foi aberta por `file://` ou por outra máquina |
| `415` ao enviar um arquivo | Extensão fora de `.pdf/.xml/.docx/.odt` |
| `422` ao enviar um arquivo | Arquivo vazio, corrompido, com senha ou de outro formato |
| `500` ao enviar um arquivo | Erro inesperado; o detalhe está em `infrastructure/logs/uploads_logs.log` |
| Resposta `{}` | Tipo não reconhecido (menos de 3 palavras-chave ou empate) ou tipo sem padrões Regex |
| Surgiu um `db.corrompido-*.json` | O `db.json` estava ilegível: a API guardou a cópia e começou um banco vazio |
| PDF escaneado sem campos | O `pypdf` só lê texto embutido; não há OCR |

## Documentação

A documentação completa do projeto está em [`vault/_Protheus.md`](vault/_Protheus.md). Consulte esse arquivo como ponto de entrada para toda a documentação do projeto.

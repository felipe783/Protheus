# Sobre o Arquivo

O Arquivo `main` é a **Borda HTTP do Sistema**, sendo responsável por iniciar a aplicação, realizar as configurações necessárias e expor os endpoints da API para atender às requisições dos clientes.

Responsabilidades:
- criar `app = FastAPI()`;
- Permitir Requisições HTTP de origens definidas 
- registrar o "Router" com `app.include_router(documentController)`.

````python
app = FastAPI()


# Precisa ser registrado antes do CORSMiddleware, para ficar por dentro dele. Um erro
# não tratado sairia sem os cabeçalhos de CORS, e o navegador esconderia o 500 real.
@app.middleware("http")
async def respond_unexpected_errors(request: Request, call_next):
    try:
        return await call_next(request)
    except Exception:
        logging.exception("Erro inesperado em %s", request.url.path)
        return JSONResponse(status_code=500, content={"detail": "Erro interno ao processar o documento."})


app.add_middleware(
    CORSMiddleware,
    # Só a própria máquina, em qualquer porta (http.server, Live Server...)
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1|0\.0\.0\.0|\[::1?\])(:\d+)?",
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
app.include_router(documentController)
````

> [!note] CORS (corrigido em 2026-12-31, verificado com `uvicorn` e `pytest`)
> - Aceita qualquer porta da própria máquina. Antes só valia a 5500 em `localhost`/`127.0.0.1`, e o endereço `http://0.0.0.0:5500` que o `http.server` mostra era bloqueado.
> - Um erro não tratado saía sem os cabeçalhos de CORS, e o navegador mostrava "blocked by CORS policy" no lugar do 500. O middleware `respond_unexpected_errors` fica por dentro do `CORSMiddleware` e resolve isso.
> - Abrir o `index.html` por `file://` (origem `null`) continua bloqueado de propósito.

Endpoint principal:

```text
POST /document/extract
```
## Comunicação

`main.py` chama diretamente o componente de [[Controller (Protheus)|Controller]] e com isso nele é chamado:

- `DocumentExtensionDetector`;
- `DocumentTypeDetector`;
- `DocumentExtractor`;
- `DocumentInput`.


# source .venv/bin/activate
# http://127.0.0.1:8000/docs

# Terminal 1
# cd FrontEnd
# python -m http.server 5500
# http://localhost:5500/

# Terminal 2
# python -m uvicorn api.main:app --reload

import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from api.routers.ControllerDocument import documentController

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

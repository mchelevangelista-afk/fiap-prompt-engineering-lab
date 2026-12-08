"""API do Quantum Knowledge Agent.

Rodar:  uvicorn main:app --reload --port 8000
"""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import agent
import config
from schemas import ChatRequest, ChatResponse

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
# Alterado GRUPO 3 — Antes: não havia um logger de domínio definido no esqueleto.
# Foi alterado: criado logger com nome "quantum" para registrar falhas de atendimento.
# Como ficou: erros do agente incluem data, nível, módulo e session_id no log.
logger = logging.getLogger("quantum")

app = FastAPI(title="Quantum Knowledge Agent", version="1.0.0")

# Alterado GRUPO 3 — Antes: o CORS não tinha uma configuração centralizada no arquivo fornecido.
# Foi alterado: mantidas apenas as origens de FRONT_ORIGENS, métodos GET/POST e Content-Type.
# Como ficou: http://localhost:5173 pode enviar mensagens ao backend em http://localhost:8000.
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.FRONT_ORIGENS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
def health() -> dict:
    # Alterado GRUPO 3 — Antes: não havia confirmação explícita usada pelo frontend.
    # Foi alterado: mantido GET /health como resposta simples de disponibilidade.
    # Como ficou: o frontend recebe {"status":"ok"} e mostra o backend online.
    return {"status": "ok"}


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    # Alterado GRUPO 3 — Antes: uma exceção do agente poderia quebrar a rota HTTP.
    # Foi alterado: toda exceção passou a ser registrada e convertida em atendimento humano.
    # Como ficou: POST /api/chat continua respondendo JSON válido mesmo quando o agente falha.
    try:
        return agent.responder(req)
    except Exception:
        # A rota nunca quebra: qualquer falha do agente vira atendimento humano.
        logger.exception("Falha ao responder (session_id=%s)", req.session_id)
        return ChatResponse(
            answer="Tive um problema para responder. Um atendente vai assumir.",
            needs_human=True,
        )

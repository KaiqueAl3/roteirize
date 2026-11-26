"""Ponto de entrada HTTP. Execute:  uvicorn app.main:app --reload
Documentação interativa: http://localhost:8000/docs
"""
from __future__ import annotations

import logging

from fastapi import FastAPI, Header, Request
from fastapi.responses import JSONResponse

from app.compartilhado.erros import (
    ErroDominio,
    IntegracaoIndisponivel,
    NaoAutorizado,
    NaoEncontrado,
    RegraViolada,
)
from app.container import Container, montar
from app.modulos.destinos.rotas import criar_router as rotas_destinos
from app.modulos.identidade.rotas import criar_router as rotas_identidade
from app.modulos.reservas.rotas import criar_router as rotas_reservas
from app.modulos.roteiros.rotas import criar_router as rotas_roteiros

_STATUS = {NaoEncontrado: 404, RegraViolada: 422, NaoAutorizado: 401, IntegracaoIndisponivel: 503}


def criar_app(container: Container | None = None) -> FastAPI:
    c = container or montar()
    app = FastAPI(
        title="Roteirize - Turismo e Roteiros Inteligentes",
        version="0.1.0",
        description="Trabalho de Arquitetura de Software - Uni-FACEF",
    )
    app.state.container = c

    def usuario_atual(authorization: str = Header(default="")) -> str:
        token = authorization.removeprefix("Bearer ").strip()
        return c.identidade.autenticar_token(token)

    @app.exception_handler(ErroDominio)
    def tratar_erro(_: Request, erro: ErroDominio) -> JSONResponse:
        status = next((s for tipo, s in _STATUS.items() if isinstance(erro, tipo)), 400)
        return JSONResponse(status_code=status, content={"erro": str(erro), "tipo": type(erro).__name__})

    app.include_router(rotas_identidade(c.identidade))
    app.include_router(rotas_destinos(c.destinos))
    app.include_router(rotas_roteiros(c.roteiros, usuario_atual))
    app.include_router(rotas_reservas(c.reservas, usuario_atual))

    @app.get("/saude", tags=["Infra"])
    def saude() -> dict:
        return {"status": "ok"}

    return app


logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
app = criar_app()

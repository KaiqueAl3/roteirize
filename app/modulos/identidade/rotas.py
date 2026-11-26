from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.modulos.identidade.servico import ServicoIdentidade


class CadastroEntrada(BaseModel):
    nome: str = Field(min_length=2)
    email: str
    senha: str = Field(min_length=8)


class LoginEntrada(BaseModel):
    email: str
    senha: str


def criar_router(servico: ServicoIdentidade) -> APIRouter:
    router = APIRouter(prefix="/auth", tags=["Identidade"])

    @router.post("/cadastro", status_code=201)
    def cadastrar(entrada: CadastroEntrada) -> dict:
        contato = servico.cadastrar(nome=entrada.nome, email=entrada.email, senha=entrada.senha)
        return {"id": contato.usuario_id, "nome": contato.nome, "email": contato.email}

    @router.post("/login")
    def login(entrada: LoginEntrada) -> dict:
        return {"token": servico.entrar(email=entrada.email, senha=entrada.senha), "tipo": "Bearer"}

    return router

"""Rotas HTTP de roteiros. O modelo pydantic da API é separado do domínio
(SolicitacaoEntrada x SolicitacaoRoteiro)."""
from __future__ import annotations

from datetime import date
from typing import Callable

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.compartilhado.tipos import Dinheiro
from app.modulos.roteiros.api import PerfilViajante
from app.modulos.roteiros.dominio import Roteiro, SolicitacaoRoteiro
from app.modulos.roteiros.servico import ServicoRoteiros


class SolicitacaoEntrada(BaseModel):
    destino_id: str
    data_inicio: date
    data_fim: date
    orcamento_reais: float = Field(gt=0)
    perfil: PerfilViajante


def _para_json(r: Roteiro) -> dict:
    return {
        "id": r.id,
        "destino": r.destino_nome,
        "perfil": r.perfil.value,
        "orcamento": str(r.orcamento_total),
        "custo_estimado": str(r.custo_total),
        "narrativa": r.narrativa,
        "dias": [
            {
                "data": d.data.isoformat(),
                "clima": d.clima.value,
                "atividades": [
                    {
                        "inicio": a.inicio.strftime("%H:%M"),
                        "fim": a.fim.strftime("%H:%M"),
                        "nome": a.nome,
                        "categoria": a.categoria.value,
                        "deslocamento_min": a.deslocamento_min,
                        "custo": str(a.custo),
                        "motivo": a.motivo,
                    }
                    for a in d.atividades
                ],
            }
            for d in r.dias
        ],
    }


def criar_router(servico: ServicoRoteiros, usuario_atual: Callable[..., str]) -> APIRouter:
    """usuario_atual vem do container, assim este módulo não importa Identidade."""
    router = APIRouter(prefix="/roteiros", tags=["Roteiros"])

    @router.post("", status_code=201)
    def gerar(entrada: SolicitacaoEntrada, usuario_id: str = Depends(usuario_atual)) -> dict:
        solicitacao = SolicitacaoRoteiro(
            usuario_id=usuario_id,
            destino_id=entrada.destino_id,
            data_inicio=entrada.data_inicio,
            data_fim=entrada.data_fim,
            orcamento_total=Dinheiro.de_reais(entrada.orcamento_reais),
            perfil=entrada.perfil,
        )
        return _para_json(servico.gerar(solicitacao))

    @router.get("")
    def listar(usuario_id: str = Depends(usuario_atual)) -> list[dict]:
        return [{"id": r.id, "destino": r.destino_nome, "dias": len(r.dias)} for r in servico.listar(usuario_id)]

    @router.get("/{roteiro_id}")
    def obter(roteiro_id: str, usuario_id: str = Depends(usuario_atual)) -> dict:
        return _para_json(servico.obter(roteiro_id=roteiro_id, usuario_id=usuario_id))

    return router

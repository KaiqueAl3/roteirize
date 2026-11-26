from __future__ import annotations

from typing import Callable

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.modulos.reservas.dominio import Reserva
from app.modulos.reservas.servico import ServicoReservas


class ReservaEntrada(BaseModel):
    roteiro_id: str
    oferta_id: str


def _para_json(r: Reserva) -> dict:
    return {
        "id": r.id,
        "status": r.status.value,
        "hospedagem": r.hospedagem,
        "checkin": r.checkin.isoformat(),
        "checkout": r.checkout.isoformat(),
        "valor": str(r.valor),
        "motivo": r.motivo,
    }


def criar_router(servico: ServicoReservas, usuario_atual: Callable[..., str]) -> APIRouter:
    router = APIRouter(prefix="/reservas", tags=["Reservas"])

    @router.get("/ofertas/{roteiro_id}")
    def ofertas(roteiro_id: str, usuario_id: str = Depends(usuario_atual)) -> list[dict]:
        return [
            {"id": o.id, "nome": o.nome, "diaria": str(o.diaria), "avaliacao": o.avaliacao}
            for o in servico.ofertas(roteiro_id=roteiro_id, usuario_id=usuario_id)
        ]

    @router.post("", status_code=201)
    def reservar(entrada: ReservaEntrada, usuario_id: str = Depends(usuario_atual)) -> dict:
        return _para_json(
            servico.reservar(roteiro_id=entrada.roteiro_id, oferta_id=entrada.oferta_id, usuario_id=usuario_id)
        )

    @router.get("/{reserva_id}")
    def obter(reserva_id: str, usuario_id: str = Depends(usuario_atual)) -> dict:
        return _para_json(servico.obter(reserva_id=reserva_id, usuario_id=usuario_id))

    return router

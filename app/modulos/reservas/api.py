"""Contrato público do módulo Reservas."""
from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from app.compartilhado.eventos import EventoDominio
from app.compartilhado.tipos import Dinheiro


class StatusReserva(StrEnum):
    PENDENTE = "pendente"
    CONFIRMADA = "confirmada"
    CANCELADA = "cancelada"
    EXPIRADA = "expirada"


@dataclass(frozen=True, kw_only=True)
class ReservaConfirmada(EventoDominio):
    reserva_id: str
    usuario_id: str
    roteiro_id: str
    hospedagem: str
    valor: Dinheiro


@dataclass(frozen=True, kw_only=True)
class ReservaNaoConcluida(EventoDominio):
    reserva_id: str
    usuario_id: str
    motivo: str

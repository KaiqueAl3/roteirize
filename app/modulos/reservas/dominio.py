"""Reserva com máquina de estados.

A ordem bloquear -> cobrar -> confirmar importa (conascência de execução),
então a própria entidade recusa transições inválidas.

O bloqueio do quarto expira (expira_em). A regra "só confirma antes de
expirar" usa o horário recebido de fora (conascência temporal explícita).
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import date, datetime

from app.compartilhado.erros import RegraViolada
from app.compartilhado.tipos import Dinheiro
from app.modulos.reservas.api import StatusReserva

_TRANSICOES = {
    StatusReserva.PENDENTE: {StatusReserva.CONFIRMADA, StatusReserva.CANCELADA, StatusReserva.EXPIRADA},
    StatusReserva.CONFIRMADA: {StatusReserva.CANCELADA},
    StatusReserva.CANCELADA: set(),
    StatusReserva.EXPIRADA: set(),
}


@dataclass(kw_only=True)
class Reserva:
    id: str
    usuario_id: str
    roteiro_id: str
    oferta_id: str
    hospedagem: str
    checkin: date
    checkout: date
    valor: Dinheiro
    codigo_bloqueio: str
    expira_em: datetime
    status: StatusReserva = StatusReserva.PENDENTE
    transacao_id: str | None = None
    motivo: str = ""

    @property
    def noites(self) -> int:
        return (self.checkout - self.checkin).days

    def chave_idempotencia(self) -> str:
        """Mesma reserva gera sempre a mesma chave, então uma nova tentativa
        não cobra duas vezes."""
        return hashlib.sha256(f"{self.id}:{self.valor.centavos}".encode()).hexdigest()[:32]

    def bloqueio_valido(self, agora: datetime) -> bool:
        return agora < self.expira_em

    def confirmar(self, *, transacao_id: str, agora: datetime) -> None:
        if not self.bloqueio_valido(agora):
            self._mudar(StatusReserva.EXPIRADA)
            self.motivo = "Bloqueio da hospedagem expirou antes da confirmação"
            raise RegraViolada(self.motivo)
        self._mudar(StatusReserva.CONFIRMADA)
        self.transacao_id = transacao_id

    def cancelar(self, motivo: str) -> None:
        self._mudar(StatusReserva.CANCELADA)
        self.motivo = motivo

    def _mudar(self, novo: StatusReserva) -> None:
        if novo not in _TRANSICOES[self.status]:
            raise RegraViolada(f"Transição inválida: {self.status.value} -> {novo.value}")
        self.status = novo

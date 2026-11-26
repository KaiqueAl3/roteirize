"""Portas de saída do módulo Reservas: hospedagem e pagamento."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Protocol

from app.compartilhado.tipos import Coordenada, Dinheiro


@dataclass(frozen=True, kw_only=True)
class OfertaHospedagem:
    id: str
    nome: str
    diaria: Dinheiro
    avaliacao: float


@dataclass(frozen=True, kw_only=True)
class BloqueioHospedagem:
    codigo: str
    expira_em: datetime  # o fornecedor segura o quarto só até este instante


@dataclass(frozen=True, kw_only=True)
class ResultadoPagamento:
    aprovado: bool
    transacao_id: str | None
    motivo: str = ""


class ProvedorHospedagem(Protocol):
    def buscar_ofertas(self, *, centro: Coordenada, checkin: date, checkout: date) -> list[OfertaHospedagem]: ...

    def bloquear(self, *, oferta_id: str, checkin: date, checkout: date) -> BloqueioHospedagem: ...

    def confirmar(self, *, codigo_bloqueio: str) -> None: ...

    def liberar(self, *, codigo_bloqueio: str) -> None: ...


class GatewayPagamento(Protocol):
    def cobrar(self, *, chave_idempotencia: str, valor: Dinheiro, descricao: str) -> ResultadoPagamento: ...

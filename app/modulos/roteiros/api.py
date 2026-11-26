"""Contrato público do módulo Roteiros."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import StrEnum
from typing import Protocol

from app.compartilhado.eventos import EventoDominio
from app.compartilhado.tipos import Coordenada


class PerfilViajante(StrEnum):
    """Perfil do viajante. Usamos enum em vez de número (1 = aventura...)
    para não depender de uma convenção combinada com o front-end.
    """

    AVENTURA = "aventura"
    CULTURAL = "cultural"
    GASTRONOMICO = "gastronomico"
    RELAXAMENTO = "relaxamento"
    FAMILIA = "familia"


@dataclass(frozen=True, kw_only=True)
class RoteiroResumoDTO:
    roteiro_id: str
    usuario_id: str
    destino_nome: str
    coordenada_destino: Coordenada
    data_inicio: date
    data_fim: date


class ConsultaRoteiros(Protocol):
    def obter_resumo(self, *, roteiro_id: str, usuario_id: str) -> RoteiroResumoDTO: ...


# ---------------- Eventos publicados por este módulo ----------------
@dataclass(frozen=True, kw_only=True)
class RoteiroGerado(EventoDominio):
    roteiro_id: str
    usuario_id: str
    destino_nome: str
    data_inicio: date
    data_fim: date
    total_atividades: int

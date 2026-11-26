"""Portas de saída do módulo Roteiros (clima, rotas e IA).

CondicaoClima e PrevisaoDiaria são o formato do nosso domínio. Cada
adaptador converte o formato do fornecedor para este.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import StrEnum
from typing import Protocol

from app.compartilhado.tipos import Coordenada


class CondicaoClima(StrEnum):
    ENSOLARADO = "ensolarado"
    NUBLADO = "nublado"
    CHUVOSO = "chuvoso"
    TEMPESTADE = "tempestade"


@dataclass(frozen=True, kw_only=True)
class PrevisaoDiaria:
    data: date
    condicao: CondicaoClima
    temp_min: float
    temp_max: float
    prob_chuva: float  # 0..1


class ProvedorClima(Protocol):
    def previsao(self, *, centro: Coordenada, inicio: date, fim: date) -> list[PrevisaoDiaria]: ...


class ProvedorRotas(Protocol):
    def tempo_deslocamento_min(self, *, origem: Coordenada, destino: Coordenada) -> int: ...


class ProvedorNarrativa(Protocol):
    """IA generativa que transforma o roteiro em um texto amigável."""

    def narrar(self, *, destino: str, perfil: str, dias: list[str]) -> str: ...

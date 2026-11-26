"""Portas de saída do módulo Destinos.

A interface fica aqui e a implementação fica em app/integracoes/lugares,
então o módulo não depende da API externa (inversão de dependência).
"""
from __future__ import annotations

from typing import Protocol

from app.compartilhado.tipos import Coordenada
from app.modulos.destinos.api import PontoInteresseDTO


class ProvedorLugares(Protocol):
    def buscar_pontos(self, *, destino_id: str, centro: Coordenada, raio_km: float) -> list[PontoInteresseDTO]: ...

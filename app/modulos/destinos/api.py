"""Contrato público do módulo Destinos."""
from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

from app.compartilhado.tipos import Coordenada, Dinheiro


class CategoriaPOI(StrEnum):
    """Categorias dos pontos de interesse.

    Cada API externa usa nomes diferentes ("museum", "tourism.attraction"...),
    então os adaptadores traduzem tudo para esta lista.
    """

    NATUREZA = "natureza"
    CULTURA = "cultura"
    GASTRONOMIA = "gastronomia"
    AVENTURA = "aventura"
    PRAIA = "praia"
    COMPRAS = "compras"
    ENTRETENIMENTO = "entretenimento"


@dataclass(frozen=True, kw_only=True)
class DestinoDTO:
    id: str
    nome: str
    uf: str
    coordenada: Coordenada


@dataclass(frozen=True, kw_only=True)
class PontoInteresseDTO:
    id: str
    nome: str
    categoria: CategoriaPOI
    coordenada: Coordenada
    duracao_media_min: int
    custo_estimado: Dinheiro
    ambiente_coberto: bool
    avaliacao: float  # 0 a 5


class ConsultaDestinos(Protocol):
    """Usado pelo módulo Roteiros. Hoje a chamada é local; se Destinos virar
    um serviço separado, basta um cliente HTTP com estes mesmos métodos.
    """

    def obter_destino(self, destino_id: str) -> DestinoDTO: ...

    def pontos_de_interesse(self, destino_id: str) -> list[PontoInteresseDTO]: ...

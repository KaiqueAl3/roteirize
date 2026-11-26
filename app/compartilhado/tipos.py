"""Tipos usados por todos os módulos (dinheiro, coordenada, relógio).

Tudo aqui é usado pelo sistema inteiro, então deve mudar o mínimo possível.
Não colocar regra de negócio neste arquivo.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Protocol
from uuid import uuid4


def novo_id(prefixo: str) -> str:
    """Gera um id com prefixo legível, ex.: 'rot_9f1c...'.

    Os módulos se referenciam só por id, sem compartilhar objetos
    (evita conascência de identidade entre módulos).
    """
    return f"{prefixo}_{uuid4().hex[:12]}"


@dataclass(frozen=True)
class Dinheiro:
    """Valor em centavos.

    Guardar sempre em centavos evita misturar float em reais com int em
    centavos (conascência de convenção vira conascência de tipo).
    """

    centavos: int
    moeda: str = "BRL"

    @classmethod
    def de_reais(cls, valor: float) -> "Dinheiro":
        return cls(int(round(valor * 100)))

    def __add__(self, outro: "Dinheiro") -> "Dinheiro":
        self._mesma_moeda(outro)
        return Dinheiro(self.centavos + outro.centavos, self.moeda)

    def __sub__(self, outro: "Dinheiro") -> "Dinheiro":
        self._mesma_moeda(outro)
        return Dinheiro(self.centavos - outro.centavos, self.moeda)

    def __mul__(self, fator: int) -> "Dinheiro":
        return Dinheiro(self.centavos * fator, self.moeda)

    def __le__(self, outro: "Dinheiro") -> bool:
        self._mesma_moeda(outro)
        return self.centavos <= outro.centavos

    def __lt__(self, outro: "Dinheiro") -> bool:
        self._mesma_moeda(outro)
        return self.centavos < outro.centavos

    def dividir(self, partes: int) -> "Dinheiro":
        return Dinheiro(self.centavos // partes, self.moeda)

    @property
    def reais(self) -> float:
        return self.centavos / 100

    def _mesma_moeda(self, outro: "Dinheiro") -> None:
        if self.moeda != outro.moeda:
            raise ValueError("Moedas diferentes")

    def __str__(self) -> str:
        return f"R$ {self.reais:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


ZERO = Dinheiro(0)


@dataclass(frozen=True)
class Coordenada:
    lat: float
    lon: float

    def distancia_km(self, outra: "Coordenada") -> float:
        """Distância em linha reta (haversine). Usada como estimativa quando o OSRM falha."""
        r = 6371.0
        p1, p2 = math.radians(self.lat), math.radians(outra.lat)
        dp = p2 - p1
        dl = math.radians(outra.lon - self.lon)
        a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
        return 2 * r * math.asin(math.sqrt(a))


class Relogio(Protocol):
    """Fonte do horário atual.

    Injetado nos serviços para que os testes consigam controlar o tempo
    (ex.: simular que o bloqueio do quarto expirou).
    """

    def agora(self) -> datetime: ...


class RelogioSistema:
    def agora(self) -> datetime:
        return datetime.now(timezone.utc)

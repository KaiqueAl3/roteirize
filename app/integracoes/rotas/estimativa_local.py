"""Estimativa sem rede: distância em linha reta * 1,4 / 30 km/h."""
from __future__ import annotations

from app.compartilhado.tipos import Coordenada


class RotasEstimativaLocal:
    def __init__(self, velocidade_kmh: float = 30.0, sinuosidade: float = 1.4) -> None:
        self._vel = velocidade_kmh
        self._fator = sinuosidade

    def tempo_deslocamento_min(self, *, origem: Coordenada, destino: Coordenada) -> int:
        km = origem.distancia_km(destino) * self._fator
        return max(5, round(km / self._vel * 60))

"""Adaptador do OSRM (tempo de deslocamento de carro)."""
from __future__ import annotations

import httpx

from app.compartilhado.tipos import Coordenada

URL = "https://router.project-osrm.org/route/v1/driving/{o_lon},{o_lat};{d_lon},{d_lat}"


class RotasOSRM:
    def __init__(self, cliente: httpx.Client | None = None, timeout_s: float = 2.0) -> None:
        self._cliente = cliente or httpx.Client(timeout=timeout_s)

    def tempo_deslocamento_min(self, *, origem: Coordenada, destino: Coordenada) -> int:
        resposta = self._cliente.get(
            URL.format(o_lon=origem.lon, o_lat=origem.lat, d_lon=destino.lon, d_lat=destino.lat),
            params={"overview": "false"},
        )
        resposta.raise_for_status()
        return max(1, round(resposta.json()["routes"][0]["duration"] / 60))

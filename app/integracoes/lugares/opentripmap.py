"""Adaptador da API OpenTripMap.

A API não informa duração, custo nem se o local é coberto, então
estimamos pela categoria.
"""
from __future__ import annotations

import httpx

from app.compartilhado.tipos import Coordenada, Dinheiro
from app.modulos.destinos.api import CategoriaPOI, PontoInteresseDTO

URL = "https://api.opentripmap.com/0.1/pt/places/radius"

_MAPA_KINDS = [
    ("museums", CategoriaPOI.CULTURA, True, 90, 30),
    ("theatres", CategoriaPOI.CULTURA, True, 120, 60),
    ("religion", CategoriaPOI.CULTURA, True, 45, 0),
    ("beaches", CategoriaPOI.PRAIA, False, 180, 0),
    ("natural", CategoriaPOI.NATUREZA, False, 120, 0),
    ("sport", CategoriaPOI.AVENTURA, False, 150, 80),
    ("foods", CategoriaPOI.GASTRONOMIA, True, 90, 90),
    ("shops", CategoriaPOI.COMPRAS, True, 90, 0),
    ("amusements", CategoriaPOI.ENTRETENIMENTO, True, 150, 100),
]


def traduzir_kinds(kinds: str) -> tuple[CategoriaPOI, bool, int, int]:
    for chave, categoria, coberto, duracao, custo in _MAPA_KINDS:
        if chave in kinds:
            return categoria, coberto, duracao, custo
    return CategoriaPOI.CULTURA, False, 60, 0


class LugaresOpenTripMap:
    def __init__(self, chave_api: str, cliente: httpx.Client | None = None, timeout_s: float = 3.0) -> None:
        self._chave = chave_api
        self._cliente = cliente or httpx.Client(timeout=timeout_s)

    def buscar_pontos(self, *, destino_id: str, centro: Coordenada, raio_km: float) -> list[PontoInteresseDTO]:
        resposta = self._cliente.get(
            URL,
            params={
                "radius": int(raio_km * 1000),
                "lat": centro.lat,
                "lon": centro.lon,
                "rate": 2,
                "format": "json",
                "limit": 40,
                "apikey": self._chave,
            },
        )
        resposta.raise_for_status()
        pontos = []
        for item in resposta.json():
            if not item.get("name"):
                continue
            categoria, coberto, duracao, custo = traduzir_kinds(item.get("kinds", ""))
            pontos.append(
                PontoInteresseDTO(
                    id=f"otm_{item['xid']}",
                    nome=item["name"],
                    categoria=categoria,
                    coordenada=Coordenada(item["point"]["lat"], item["point"]["lon"]),
                    duracao_media_min=duracao,
                    custo_estimado=Dinheiro.de_reais(custo),
                    ambiente_coberto=coberto,
                    avaliacao=min(5.0, 2.0 + float(item.get("rate", 1))),
                )
            )
        return pontos

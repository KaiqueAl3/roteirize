"""Adaptador da API OpenWeather (previsão de 5 dias).

Os códigos de condição da OpenWeather (2xx tempestade, 5xx chuva, 800 céu
limpo...) só aparecem neste arquivo. O resto do sistema usa CondicaoClima.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime

import httpx

from app.compartilhado.tipos import Coordenada
from app.modulos.roteiros.portas import CondicaoClima, PrevisaoDiaria

URL = "https://api.openweathermap.org/data/2.5/forecast"


def traduzir_codigo(codigo: int) -> CondicaoClima:
    if 200 <= codigo < 300:
        return CondicaoClima.TEMPESTADE
    if 300 <= codigo < 600:
        return CondicaoClima.CHUVOSO
    if codigo == 800:
        return CondicaoClima.ENSOLARADO
    return CondicaoClima.NUBLADO


_GRAVIDADE = [CondicaoClima.ENSOLARADO, CondicaoClima.NUBLADO, CondicaoClima.CHUVOSO, CondicaoClima.TEMPESTADE]


class ClimaOpenWeather:
    def __init__(self, chave_api: str, cliente: httpx.Client | None = None, timeout_s: float = 3.0) -> None:
        self._chave = chave_api
        self._cliente = cliente or httpx.Client(timeout=timeout_s)

    def previsao(self, *, centro: Coordenada, inicio: date, fim: date) -> list[PrevisaoDiaria]:
        resposta = self._cliente.get(
            URL, params={"lat": centro.lat, "lon": centro.lon, "appid": self._chave, "units": "metric", "lang": "pt_br"}
        )
        resposta.raise_for_status()
        por_dia: dict[date, list[dict]] = defaultdict(list)
        for item in resposta.json()["list"]:
            dia = datetime.fromtimestamp(item["dt"]).date()
            if inicio <= dia <= fim:
                por_dia[dia].append(item)
        previsoes = []
        for dia, itens in sorted(por_dia.items()):
            condicoes = [traduzir_codigo(i["weather"][0]["id"]) for i in itens]
            previsoes.append(
                PrevisaoDiaria(
                    data=dia,
                    condicao=max(condicoes, key=_GRAVIDADE.index),  # pior condição do dia
                    temp_min=min(i["main"]["temp_min"] for i in itens),
                    temp_max=max(i["main"]["temp_max"] for i in itens),
                    prob_chuva=max(i.get("pop", 0.0) for i in itens),
                )
            )
        return previsoes

"""Clima simulado. A mesma data sempre gera a mesma previsão.
Usado nos testes e como alternativa quando a OpenWeather não responde.
"""
from __future__ import annotations

import hashlib
from datetime import date, timedelta

from app.compartilhado.tipos import Coordenada
from app.modulos.roteiros.portas import CondicaoClima, PrevisaoDiaria

_CICLO = [CondicaoClima.ENSOLARADO, CondicaoClima.ENSOLARADO, CondicaoClima.NUBLADO, CondicaoClima.CHUVOSO]


class ClimaSimulado:
    def __init__(self, forcar: CondicaoClima | None = None) -> None:
        self._forcar = forcar

    def previsao(self, *, centro: Coordenada, inicio: date, fim: date) -> list[PrevisaoDiaria]:
        dias = []
        atual = inicio
        while atual <= fim:
            semente = int(hashlib.md5(f"{centro.lat:.2f}{centro.lon:.2f}{atual}".encode()).hexdigest(), 16)
            condicao = self._forcar or _CICLO[semente % len(_CICLO)]
            base = 18 + (semente % 10)
            dias.append(
                PrevisaoDiaria(
                    data=atual,
                    condicao=condicao,
                    temp_min=base - 5,
                    temp_max=base + 5,
                    prob_chuva=0.8 if condicao is CondicaoClima.CHUVOSO else 0.1,
                )
            )
            atual += timedelta(days=1)
        return dias

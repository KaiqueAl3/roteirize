"""Cache, disjuntor (circuit breaker) e alternativa local para as integrações.

Cada classe implementa a mesma porta que envolve, então o módulo de negócio
não percebe a diferença.
"""
from __future__ import annotations

import logging
from datetime import date, timedelta
from typing import Callable, TypeVar

from app.compartilhado.erros import IntegracaoIndisponivel
from app.compartilhado.tipos import Coordenada, Relogio
from app.modulos.destinos.api import PontoInteresseDTO
from app.modulos.destinos.portas import ProvedorLugares
from app.modulos.roteiros.portas import PrevisaoDiaria, ProvedorClima, ProvedorNarrativa, ProvedorRotas

log = logging.getLogger("roteirize.integracoes")
T = TypeVar("T")


class Disjuntor:
    """Depois de N falhas seguidas para de chamar o fornecedor por um tempo."""

    def __init__(self, nome: str, relogio: Relogio, falhas_para_abrir: int = 3, espera: timedelta = timedelta(seconds=30)):
        self.nome = nome
        self._relogio = relogio
        self._limite = falhas_para_abrir
        self._espera = espera
        self._falhas = 0
        self._aberto_ate = None

    @property
    def aberto(self) -> bool:
        return self._aberto_ate is not None and self._relogio.agora() < self._aberto_ate

    def executar(self, chamada: Callable[[], T], reserva: Callable[[], T] | None = None) -> T:
        if self.aberto:
            return self._usar_reserva(reserva, "disjuntor aberto")
        try:
            resultado = chamada()
        except Exception as erro:  # noqa: BLE001
            self._falhas += 1
            if self._falhas >= self._limite:
                self._aberto_ate = self._relogio.agora() + self._espera
                log.warning("Disjuntor %s aberto após %d falhas", self.nome, self._falhas)
            return self._usar_reserva(reserva, str(erro))
        self._falhas, self._aberto_ate = 0, None
        return resultado

    def _usar_reserva(self, reserva: Callable[[], T] | None, motivo: str) -> T:
        if reserva is None:
            raise IntegracaoIndisponivel(f"{self.nome} indisponível ({motivo})")
        log.info("%s: usando alternativa (%s)", self.nome, motivo)
        return reserva()


class CacheTTL:
    def __init__(self, relogio: Relogio, ttl: timedelta) -> None:
        self._relogio, self._ttl = relogio, ttl
        self._dados: dict = {}

    def obter_ou_calcular(self, chave, calcular: Callable[[], T]) -> T:
        agora = self._relogio.agora()
        if chave in self._dados and self._dados[chave][0] > agora:
            return self._dados[chave][1]
        valor = calcular()
        self._dados[chave] = (agora + self._ttl, valor)
        return valor


# decoradores de cada porta
class ClimaResiliente:
    def __init__(self, primario: ProvedorClima, reserva: ProvedorClima, relogio: Relogio) -> None:
        self._primario, self._reserva = primario, reserva
        self._disjuntor = Disjuntor("clima", relogio)
        self._cache = CacheTTL(relogio, timedelta(hours=3))

    def previsao(self, *, centro: Coordenada, inicio: date, fim: date) -> list[PrevisaoDiaria]:
        chave = (round(centro.lat, 2), round(centro.lon, 2), inicio, fim)
        return self._cache.obter_ou_calcular(
            chave,
            lambda: self._disjuntor.executar(
                lambda: self._primario.previsao(centro=centro, inicio=inicio, fim=fim),
                lambda: self._reserva.previsao(centro=centro, inicio=inicio, fim=fim),
            ),
        )


class LugaresResilientes:
    def __init__(self, primario: ProvedorLugares, reserva: ProvedorLugares, relogio: Relogio) -> None:
        self._primario, self._reserva = primario, reserva
        self._disjuntor = Disjuntor("lugares", relogio)
        self._cache = CacheTTL(relogio, timedelta(hours=24))

    def buscar_pontos(self, *, destino_id: str, centro: Coordenada, raio_km: float) -> list[PontoInteresseDTO]:
        return self._cache.obter_ou_calcular(
            (destino_id, raio_km),
            lambda: self._disjuntor.executar(
                lambda: self._primario.buscar_pontos(destino_id=destino_id, centro=centro, raio_km=raio_km),
                lambda: self._reserva.buscar_pontos(destino_id=destino_id, centro=centro, raio_km=raio_km),
            ),
        )


class RotasResilientes:
    def __init__(self, primario: ProvedorRotas, reserva: ProvedorRotas, relogio: Relogio) -> None:
        self._primario, self._reserva = primario, reserva
        self._disjuntor = Disjuntor("rotas", relogio)

    def tempo_deslocamento_min(self, *, origem: Coordenada, destino: Coordenada) -> int:
        return self._disjuntor.executar(
            lambda: self._primario.tempo_deslocamento_min(origem=origem, destino=destino),
            lambda: self._reserva.tempo_deslocamento_min(origem=origem, destino=destino),
        )


class NarrativaResiliente:
    def __init__(self, primario: ProvedorNarrativa, reserva: ProvedorNarrativa, relogio: Relogio) -> None:
        self._primario, self._reserva = primario, reserva
        self._disjuntor = Disjuntor("narrativa-ia", relogio, falhas_para_abrir=2)

    def narrar(self, *, destino: str, perfil: str, dias: list[str]) -> str:
        return self._disjuntor.executar(
            lambda: self._primario.narrar(destino=destino, perfil=perfil, dias=dias),
            lambda: self._reserva.narrar(destino=destino, perfil=perfil, dias=dias),
        )

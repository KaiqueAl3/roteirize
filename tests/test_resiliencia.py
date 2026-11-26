from __future__ import annotations

from datetime import date

import pytest

from app.compartilhado.erros import IntegracaoIndisponivel
from app.compartilhado.tipos import Coordenada
from app.integracoes.clima.openweather import traduzir_codigo
from app.integracoes.clima.simulado import ClimaSimulado
from app.integracoes.resiliencia import ClimaResiliente, Disjuntor
from app.modulos.roteiros.portas import CondicaoClima

CENTRO = Coordenada(-22.9, -43.2)


class ClimaQuebrado:
    def __init__(self) -> None:
        self.chamadas = 0

    def previsao(self, **_):
        self.chamadas += 1
        raise TimeoutError("OpenWeather não respondeu")


def test_fallback_quando_fornecedor_cai(relogio):
    clima = ClimaResiliente(ClimaQuebrado(), ClimaSimulado(), relogio)
    previsoes = clima.previsao(centro=CENTRO, inicio=date(2026, 12, 1), fim=date(2026, 12, 3))
    assert len(previsoes) == 3


def test_disjuntor_abre_e_para_de_chamar_o_fornecedor(relogio):
    quebrado = ClimaQuebrado()
    disjuntor = Disjuntor("clima", relogio, falhas_para_abrir=3)
    for _ in range(5):
        disjuntor.executar(lambda: quebrado.previsao(), lambda: [])
    assert disjuntor.aberto
    assert quebrado.chamadas == 3  # as 2 últimas nem chegaram ao fornecedor
    relogio.avancar(seconds=31)
    assert not disjuntor.aberto


def test_sem_alternativa_lanca_erro_de_integracao(relogio):
    with pytest.raises(IntegracaoIndisponivel):
        Disjuntor("x", relogio).executar(lambda: 1 / 0)


def test_cache_evita_chamadas_repetidas(relogio):
    class Contador(ClimaSimulado):
        chamadas = 0

        def previsao(self, **kw):
            Contador.chamadas += 1
            return super().previsao(**kw)

    clima = ClimaResiliente(Contador(), ClimaSimulado(), relogio)
    for _ in range(3):
        clima.previsao(centro=CENTRO, inicio=date(2026, 12, 1), fim=date(2026, 12, 1))
    assert Contador.chamadas == 1


@pytest.mark.parametrize("codigo,esperado", [(211, CondicaoClima.TEMPESTADE), (501, CondicaoClima.CHUVOSO),
                                             (800, CondicaoClima.ENSOLARADO), (803, CondicaoClima.NUBLADO)])
def test_camada_anticorrupcao_traduz_convencao_do_fornecedor(codigo, esperado):
    assert traduzir_codigo(codigo) is esperado

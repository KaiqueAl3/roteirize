"""Monta a aplicação (composition root).

É o único arquivo que conhece as classes concretas. Para trocar o modo
simulado pelo real, ou um módulo local por um serviço HTTP, só este
arquivo muda.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

from app.compartilhado.eventos import BarramentoEmMemoria
from app.compartilhado.tipos import Relogio, RelogioSistema
from app.integracoes.clima.simulado import ClimaSimulado
from app.integracoes.hospedagem.simulado import HospedagemSimulada
from app.integracoes.lugares.simulado import LugaresSimulados
from app.integracoes.narrativa.modelo_texto import NarrativaModeloTexto
from app.integracoes.notificacao.console import CanalConsole
from app.integracoes.pagamento.simulado import PagamentoSimulado
from app.integracoes.resiliencia import ClimaResiliente, LugaresResilientes, NarrativaResiliente, RotasResilientes
from app.integracoes.rotas.estimativa_local import RotasEstimativaLocal
from app.modulos.destinos.servico import ServicoDestinos
from app.modulos.identidade.servico import ServicoIdentidade
from app.modulos.notificacoes.servico import ServicoNotificacoes
from app.modulos.reservas.servico import ServicoReservas
from app.modulos.roteiros.repositorio import RepositorioRoteirosEmMemoria
from app.modulos.roteiros.servico import ServicoRoteiros


@dataclass
class Container:
    relogio: Relogio
    barramento: BarramentoEmMemoria
    identidade: ServicoIdentidade
    destinos: ServicoDestinos
    roteiros: ServicoRoteiros
    reservas: ServicoReservas
    notificacoes: ServicoNotificacoes
    canal_notificacao: CanalConsole
    hospedagem: HospedagemSimulada
    pagamento: PagamentoSimulado


def _integracoes_reais(relogio: Relogio):
    """ROTEIRIZE_MODO=real. Cada integração real tem uma alternativa local."""
    from app.integracoes.clima.openweather import ClimaOpenWeather
    from app.integracoes.lugares.opentripmap import LugaresOpenTripMap
    from app.integracoes.narrativa.llm import NarrativaLLM
    from app.integracoes.rotas.osrm import RotasOSRM

    clima = ClimaResiliente(ClimaOpenWeather(os.environ["OPENWEATHER_KEY"]), ClimaSimulado(), relogio)
    lugares = LugaresResilientes(LugaresOpenTripMap(os.environ["OPENTRIPMAP_KEY"]), LugaresSimulados(), relogio)
    rotas = RotasResilientes(RotasOSRM(), RotasEstimativaLocal(), relogio)
    narrativa = NarrativaResiliente(
        NarrativaLLM(os.environ["LLM_URL"], os.environ["LLM_KEY"], os.environ.get("LLM_MODELO", "modelo-padrao")),
        NarrativaModeloTexto(),
        relogio,
    )
    return clima, lugares, rotas, narrativa


def montar(
    *,
    modo: str | None = None,
    relogio: Relogio | None = None,
    eventos_assincronos: bool = True,
    clima=None,
) -> Container:
    modo = modo or os.environ.get("ROTEIRIZE_MODO", "simulado")
    relogio = relogio or RelogioSistema()
    barramento = BarramentoEmMemoria(assincrono=eventos_assincronos)

    if modo == "real":
        clima_p, lugares, rotas, narrativa = _integracoes_reais(relogio)
    else:
        clima_p, lugares, rotas, narrativa = ClimaSimulado(), LugaresSimulados(), RotasEstimativaLocal(), NarrativaModeloTexto()
    clima_p = clima or clima_p

    identidade = ServicoIdentidade()
    destinos = ServicoDestinos(lugares)
    roteiros = ServicoRoteiros(
        destinos=destinos,
        clima=clima_p,
        rotas=rotas,
        narrativa=narrativa,
        repositorio=RepositorioRoteirosEmMemoria(),
        barramento=barramento,
        relogio=relogio,
    )
    hospedagem = HospedagemSimulada(relogio)
    pagamento = PagamentoSimulado()
    reservas = ServicoReservas(
        roteiros=roteiros, hospedagem=hospedagem, pagamento=pagamento, barramento=barramento, relogio=relogio
    )
    canal = CanalConsole()
    notificacoes = ServicoNotificacoes(usuarios=identidade, canal=canal)
    notificacoes.registrar_assinaturas(barramento)

    return Container(
        relogio=relogio,
        barramento=barramento,
        identidade=identidade,
        destinos=destinos,
        roteiros=roteiros,
        reservas=reservas,
        notificacoes=notificacoes,
        canal_notificacao=canal,
        hospedagem=hospedagem,
        pagamento=pagamento,
    )

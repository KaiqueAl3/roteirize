from __future__ import annotations

from datetime import date, time

import pytest

from app.compartilhado.erros import RegraViolada
from app.compartilhado.tipos import Dinheiro
from app.container import montar
from app.integracoes.clima.simulado import ClimaSimulado
from app.modulos.roteiros.api import PerfilViajante
from app.modulos.roteiros.dominio import SolicitacaoRoteiro
from app.modulos.roteiros.portas import CondicaoClima
from tests.conftest import solicitacao


def test_solicitacao_nao_aceita_argumentos_posicionais():
    """Chamada posicional tem que dar erro (posição -> nome)."""
    with pytest.raises(TypeError):
        SolicitacaoRoteiro("usr_1", "rio-de-janeiro", date(2026, 12, 12), date(2026, 12, 10),  # type: ignore[misc]
                           Dinheiro.de_reais(100), PerfilViajante.CULTURAL)


def test_datas_invertidas_sao_rejeitadas(usuario):
    with pytest.raises(RegraViolada):
        solicitacao(usuario, data_inicio=date(2026, 12, 12), data_fim=date(2026, 12, 10))


def test_roteiro_respeita_janela_de_horario_e_orcamento(container, usuario):
    roteiro = container.roteiros.gerar(solicitacao(usuario))
    assert len(roteiro.dias) == 3
    assert roteiro.total_atividades > 0
    assert roteiro.custo_total <= roteiro.orcamento_total
    for dia in roteiro.dias:
        for atividade in dia.atividades:
            assert time(9, 0) <= atividade.inicio and atividade.fim <= time(18, 0)


def test_nenhum_ponto_se_repete_entre_os_dias(container, usuario):
    roteiro = container.roteiros.gerar(solicitacao(usuario))
    ids = [a.ponto_id for d in roteiro.dias for a in d.atividades]
    assert len(ids) == len(set(ids))


def test_em_dia_de_tempestade_so_entram_locais_cobertos(relogio, usuario):
    c = montar(modo="simulado", relogio=relogio, eventos_assincronos=False, clima=ClimaSimulado(forcar=CondicaoClima.TEMPESTADE))
    uid = c.identidade.cadastrar(nome="Ana", email="ana@exemplo.com", senha="segredo123").usuario_id
    roteiro = c.roteiros.gerar(solicitacao(uid))
    pontos = {p.id: p for p in c.destinos.pontos_de_interesse("rio-de-janeiro")}
    for dia in roteiro.dias:
        assert all(pontos[a.ponto_id].ambiente_coberto for a in dia.atividades)


def test_perfil_muda_o_roteiro(container, usuario):
    aventura = container.roteiros.gerar(solicitacao(usuario, perfil=PerfilViajante.AVENTURA))
    cultural = container.roteiros.gerar(solicitacao(usuario, perfil=PerfilViajante.CULTURAL))
    assert aventura.dias[0].atividades[0].ponto_id != cultural.dias[0].atividades[0].ponto_id


def test_gerar_roteiro_publica_evento_e_notifica(container, usuario):
    container.roteiros.gerar(solicitacao(usuario))
    enviadas = container.canal_notificacao.enviadas
    assert len(enviadas) == 1 and "Rio de Janeiro" in enviadas[0]["assunto"]


def test_falha_no_assinante_nao_desfaz_o_roteiro(container, usuario):
    """Se a notificação falhar, o roteiro continua salvo."""
    def quebra(**_):
        raise RuntimeError("SMTP fora do ar")

    container.canal_notificacao.enviar = quebra  # type: ignore[method-assign]
    roteiro = container.roteiros.gerar(solicitacao(usuario))
    assert container.roteiros.obter(roteiro_id=roteiro.id, usuario_id=usuario) is roteiro
    assert container.barramento.falhas

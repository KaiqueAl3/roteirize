from __future__ import annotations

from datetime import timedelta

import pytest

from app.compartilhado.erros import RegraViolada
from app.compartilhado.tipos import Dinheiro
from app.modulos.reservas.api import StatusReserva
from tests.conftest import solicitacao


@pytest.fixture
def roteiro_id(container, usuario):
    return container.roteiros.gerar(solicitacao(usuario)).id


def test_reserva_feliz_confirma_e_notifica(container, usuario, roteiro_id):
    reserva = container.reservas.reservar(roteiro_id=roteiro_id, oferta_id="htl-conforto", usuario_id=usuario)
    assert reserva.status is StatusReserva.CONFIRMADA
    assert container.hospedagem.bloqueios[reserva.codigo_bloqueio] == "confirmado"
    assert any(n["assunto"] == "Reserva confirmada" for n in container.canal_notificacao.enviadas)


def test_pagamento_recusado_compensa_liberando_o_quarto(container, usuario, roteiro_id):
    container.pagamento._limite = Dinheiro.de_reais(100)
    reserva = container.reservas.reservar(roteiro_id=roteiro_id, oferta_id="htl-premium", usuario_id=usuario)
    assert reserva.status is StatusReserva.CANCELADA
    assert container.hospedagem.bloqueios[reserva.codigo_bloqueio] == "liberado"


def test_bloqueio_expirado_impede_confirmacao(container, usuario, roteiro_id, relogio):
    """Pagamento demorou mais que o bloqueio: reserva expira."""
    gateway_original = container.pagamento.cobrar

    def pagamento_lento(**kwargs):
        relogio.avancar(minutes=16)  # gateway demorou mais que a validade do bloqueio
        return gateway_original(**kwargs)

    container.pagamento.cobrar = pagamento_lento  # type: ignore[method-assign]
    reserva = container.reservas.reservar(roteiro_id=roteiro_id, oferta_id="htl-conforto", usuario_id=usuario)
    assert reserva.status is StatusReserva.EXPIRADA
    assert container.hospedagem.bloqueios[reserva.codigo_bloqueio] == "liberado"


def test_maquina_de_estados_impede_ordem_errada(container, usuario, roteiro_id, relogio):
    """Não dá para confirmar uma reserva cancelada."""
    reserva = container.reservas.reservar(roteiro_id=roteiro_id, oferta_id="htl-conforto", usuario_id=usuario)
    reserva.cancelar("desistência")
    with pytest.raises(RegraViolada):
        reserva.confirmar(transacao_id="x", agora=relogio.agora())


def test_cobranca_e_idempotente(container, usuario, roteiro_id):
    reserva = container.reservas.reservar(roteiro_id=roteiro_id, oferta_id="htl-conforto", usuario_id=usuario)
    antes = container.pagamento.cobrancas_efetivas
    repetido = container.pagamento.cobrar(chave_idempotencia=reserva.chave_idempotencia(), valor=reserva.valor, descricao="retry")
    assert repetido.transacao_id == reserva.transacao_id
    assert container.pagamento.cobrancas_efetivas == antes


def test_usuario_nao_reserva_roteiro_de_outro(container, roteiro_id):
    from app.compartilhado.erros import NaoEncontrado

    intruso = container.identidade.cadastrar(nome="Outro", email="outro@exemplo.com", senha="segredo123").usuario_id
    with pytest.raises(NaoEncontrado):
        container.reservas.reservar(roteiro_id=roteiro_id, oferta_id="htl-conforto", usuario_id=intruso)

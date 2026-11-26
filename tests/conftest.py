from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import pytest

from app.compartilhado.tipos import Dinheiro
from app.container import montar
from app.modulos.roteiros.api import PerfilViajante
from app.modulos.roteiros.dominio import SolicitacaoRoteiro


class RelogioFalso:
    """Relógio que o teste consegue avançar."""

    def __init__(self) -> None:
        self.instante = datetime(2026, 11, 20, 12, 0, tzinfo=timezone.utc)

    def agora(self) -> datetime:
        return self.instante

    def avancar(self, **kwargs) -> None:
        self.instante += timedelta(**kwargs)


@pytest.fixture
def relogio():
    return RelogioFalso()


@pytest.fixture
def container(relogio):
    return montar(modo="simulado", relogio=relogio, eventos_assincronos=False)


@pytest.fixture
def usuario(container):
    contato = container.identidade.cadastrar(nome="Kaique", email="kaique@exemplo.com", senha="segredo123")
    return contato.usuario_id


def solicitacao(usuario_id: str, **mudancas) -> SolicitacaoRoteiro:
    base = dict(
        usuario_id=usuario_id,
        destino_id="rio-de-janeiro",
        data_inicio=date(2026, 12, 10),
        data_fim=date(2026, 12, 12),
        orcamento_total=Dinheiro.de_reais(1500),
        perfil=PerfilViajante.CULTURAL,
    )
    base.update(mudancas)
    return SolicitacaoRoteiro(**base)

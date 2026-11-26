"""Fornecedor de hospedagem simulado. O bloqueio do quarto vale 15 minutos."""
from __future__ import annotations

from datetime import date, timedelta

from app.compartilhado.erros import NaoEncontrado, RegraViolada
from app.compartilhado.tipos import Coordenada, Dinheiro, Relogio, novo_id
from app.modulos.reservas.portas import BloqueioHospedagem, OfertaHospedagem

_OFERTAS = [
    OfertaHospedagem(id="htl-economico", nome="Pousada Econômica", diaria=Dinheiro.de_reais(180), avaliacao=4.1),
    OfertaHospedagem(id="htl-conforto", nome="Hotel Conforto", diaria=Dinheiro.de_reais(390), avaliacao=4.5),
    OfertaHospedagem(id="htl-premium", nome="Resort Premium", diaria=Dinheiro.de_reais(1250), avaliacao=4.9),
]


class HospedagemSimulada:
    def __init__(self, relogio: Relogio, validade: timedelta = timedelta(minutes=15)) -> None:
        self._relogio = relogio
        self._validade = validade
        self.bloqueios: dict[str, str] = {}  # codigo -> estado ("bloqueado"/"confirmado"/"liberado")

    def buscar_ofertas(self, *, centro: Coordenada, checkin: date, checkout: date) -> list[OfertaHospedagem]:
        return list(_OFERTAS)

    def bloquear(self, *, oferta_id: str, checkin: date, checkout: date) -> BloqueioHospedagem:
        if oferta_id not in {o.id for o in _OFERTAS}:
            raise NaoEncontrado("Oferta inexistente no fornecedor")
        codigo = novo_id("blq")
        self.bloqueios[codigo] = "bloqueado"
        return BloqueioHospedagem(codigo=codigo, expira_em=self._relogio.agora() + self._validade)

    def confirmar(self, *, codigo_bloqueio: str) -> None:
        if self.bloqueios.get(codigo_bloqueio) != "bloqueado":
            raise RegraViolada("Bloqueio inexistente ou já utilizado")
        self.bloqueios[codigo_bloqueio] = "confirmado"

    def liberar(self, *, codigo_bloqueio: str) -> None:
        self.bloqueios[codigo_bloqueio] = "liberado"

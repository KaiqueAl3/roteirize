from __future__ import annotations

from app.compartilhado.erros import NaoEncontrado, RegraViolada
from app.compartilhado.eventos import BarramentoEventos
from app.compartilhado.tipos import Relogio, novo_id
from app.modulos.reservas.api import ReservaConfirmada, ReservaNaoConcluida
from app.modulos.reservas.dominio import Reserva
from app.modulos.reservas.portas import GatewayPagamento, OfertaHospedagem, ProvedorHospedagem
from app.modulos.roteiros.api import ConsultaRoteiros


class ServicoReservas:
    def __init__(
        self,
        *,
        roteiros: ConsultaRoteiros,
        hospedagem: ProvedorHospedagem,
        pagamento: GatewayPagamento,
        barramento: BarramentoEventos,
        relogio: Relogio,
    ) -> None:
        self._roteiros = roteiros
        self._hospedagem = hospedagem
        self._pagamento = pagamento
        self._barramento = barramento
        self._relogio = relogio
        self._reservas: dict[str, Reserva] = {}

    def ofertas(self, *, roteiro_id: str, usuario_id: str) -> list[OfertaHospedagem]:
        resumo = self._roteiros.obter_resumo(roteiro_id=roteiro_id, usuario_id=usuario_id)
        return self._hospedagem.buscar_ofertas(
            centro=resumo.coordenada_destino, checkin=resumo.data_inicio, checkout=resumo.data_fim
        )

    def reservar(self, *, roteiro_id: str, oferta_id: str, usuario_id: str) -> Reserva:
        """Bloqueia o quarto, cobra e confirma. Se o pagamento falhar ou o
        bloqueio expirar, libera o quarto (compensação).
        """
        resumo = self._roteiros.obter_resumo(roteiro_id=roteiro_id, usuario_id=usuario_id)
        oferta = next((o for o in self.ofertas(roteiro_id=roteiro_id, usuario_id=usuario_id) if o.id == oferta_id), None)
        if not oferta:
            raise NaoEncontrado("Oferta de hospedagem não encontrada")

        checkin, checkout = resumo.data_inicio, resumo.data_fim
        bloqueio = self._hospedagem.bloquear(oferta_id=oferta.id, checkin=checkin, checkout=checkout)
        noites = max((checkout - checkin).days, 1)
        reserva = Reserva(
            id=novo_id("res"),
            usuario_id=usuario_id,
            roteiro_id=roteiro_id,
            oferta_id=oferta.id,
            hospedagem=oferta.nome,
            checkin=checkin,
            checkout=checkout,
            valor=oferta.diaria * noites,
            codigo_bloqueio=bloqueio.codigo,
            expira_em=bloqueio.expira_em,
        )
        self._reservas[reserva.id] = reserva

        pagamento = self._pagamento.cobrar(
            chave_idempotencia=reserva.chave_idempotencia(),
            valor=reserva.valor,
            descricao=f"{oferta.nome} ({noites} noite(s))",
        )
        if not pagamento.aprovado:
            return self._compensar(reserva, f"Pagamento recusado: {pagamento.motivo}")

        try:
            reserva.confirmar(transacao_id=pagamento.transacao_id or "", agora=self._relogio.agora())
        except RegraViolada as erro:  # bloqueio expirou
            return self._compensar(reserva, str(erro), ja_marcada=True)

        self._hospedagem.confirmar(codigo_bloqueio=reserva.codigo_bloqueio)
        self._barramento.publicar(
            ReservaConfirmada(
                reserva_id=reserva.id,
                usuario_id=usuario_id,
                roteiro_id=roteiro_id,
                hospedagem=reserva.hospedagem,
                valor=reserva.valor,
            )
        )
        return reserva

    def obter(self, *, reserva_id: str, usuario_id: str) -> Reserva:
        reserva = self._reservas.get(reserva_id)
        if not reserva or reserva.usuario_id != usuario_id:
            raise NaoEncontrado("Reserva não encontrada")
        return reserva

    def _compensar(self, reserva: Reserva, motivo: str, ja_marcada: bool = False) -> Reserva:
        self._hospedagem.liberar(codigo_bloqueio=reserva.codigo_bloqueio)
        if not ja_marcada:
            reserva.cancelar(motivo)
        self._barramento.publicar(
            ReservaNaoConcluida(reserva_id=reserva.id, usuario_id=reserva.usuario_id, motivo=reserva.motivo)
        )
        return reserva

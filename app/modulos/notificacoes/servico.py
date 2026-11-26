"""Módulo de notificações. Só reage a eventos, ninguém chama direto.

Assim Roteiros e Reservas não precisam saber que existe envio de e-mail.
"""
from __future__ import annotations

from app.compartilhado.eventos import BarramentoEventos
from app.modulos.identidade.api import ConsultaUsuarios
from app.modulos.notificacoes.portas import CanalNotificacao
from app.modulos.reservas.api import ReservaConfirmada, ReservaNaoConcluida
from app.modulos.roteiros.api import RoteiroGerado


class ServicoNotificacoes:
    def __init__(self, *, usuarios: ConsultaUsuarios, canal: CanalNotificacao) -> None:
        self._usuarios = usuarios
        self._canal = canal

    def registrar_assinaturas(self, barramento: BarramentoEventos) -> None:
        barramento.assinar(RoteiroGerado, self.ao_gerar_roteiro)
        barramento.assinar(ReservaConfirmada, self.ao_confirmar_reserva)
        barramento.assinar(ReservaNaoConcluida, self.ao_falhar_reserva)

    def ao_gerar_roteiro(self, evento: RoteiroGerado) -> None:
        contato = self._usuarios.obter_contato(evento.usuario_id)
        self._canal.enviar(
            destinatario=contato.email,
            assunto=f"Seu roteiro para {evento.destino_nome} está pronto!",
            corpo=(
                f"Olá, {contato.nome}! Montamos {evento.total_atividades} atividades entre "
                f"{evento.data_inicio:%d/%m} e {evento.data_fim:%d/%m}."
            ),
        )

    def ao_confirmar_reserva(self, evento: ReservaConfirmada) -> None:
        contato = self._usuarios.obter_contato(evento.usuario_id)
        self._canal.enviar(
            destinatario=contato.email,
            assunto="Reserva confirmada",
            corpo=f"{evento.hospedagem} confirmada. Valor: {evento.valor}.",
        )

    def ao_falhar_reserva(self, evento: ReservaNaoConcluida) -> None:
        contato = self._usuarios.obter_contato(evento.usuario_id)
        self._canal.enviar(destinatario=contato.email, assunto="Reserva não concluída", corpo=evento.motivo)

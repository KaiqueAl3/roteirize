"""Caso de uso de geração de roteiros. Só coordena: a regra fica no
planejador e no domínio, e as integrações ficam atrás das portas.
"""
from __future__ import annotations

from app.compartilhado.erros import NaoEncontrado
from app.compartilhado.eventos import BarramentoEventos
from app.compartilhado.tipos import Coordenada, Relogio, novo_id
from app.modulos.destinos.api import ConsultaDestinos
from app.modulos.roteiros.api import RoteiroGerado, RoteiroResumoDTO
from app.modulos.roteiros.dominio import Roteiro, SolicitacaoRoteiro
from app.modulos.roteiros.planejador import PlanejadorRoteiros
from app.modulos.roteiros.portas import ProvedorClima, ProvedorNarrativa, ProvedorRotas
from app.modulos.roteiros.repositorio import RepositorioRoteiros


class ServicoRoteiros:
    def __init__(
        self,
        *,
        destinos: ConsultaDestinos,
        clima: ProvedorClima,
        rotas: ProvedorRotas,
        narrativa: ProvedorNarrativa,
        repositorio: RepositorioRoteiros,
        barramento: BarramentoEventos,
        relogio: Relogio,
        planejador: PlanejadorRoteiros | None = None,
    ) -> None:
        # recebe só interfaces; as classes concretas são escolhidas no container.py
        self._destinos = destinos
        self._clima = clima
        self._rotas = rotas
        self._narrativa = narrativa
        self._repo = repositorio
        self._barramento = barramento
        self._relogio = relogio
        self._planejador = planejador or PlanejadorRoteiros()

    def gerar(self, solicitacao: SolicitacaoRoteiro) -> Roteiro:
        destino = self._destinos.obter_destino(solicitacao.destino_id)
        pontos = self._destinos.pontos_de_interesse(solicitacao.destino_id)
        previsoes = self._clima.previsao(
            centro=destino.coordenada, inicio=solicitacao.data_inicio, fim=solicitacao.data_fim
        )

        def deslocamento(a: Coordenada, b: Coordenada) -> int:
            return self._rotas.tempo_deslocamento_min(origem=a, destino=b)

        dias = self._planejador.planejar(
            solicitacao=solicitacao, pontos=pontos, previsoes=previsoes, tempo_deslocamento=deslocamento
        )
        roteiro = Roteiro(
            id=novo_id("rot"),
            usuario_id=solicitacao.usuario_id,
            destino_id=destino.id,
            destino_nome=destino.nome,
            perfil=solicitacao.perfil,
            orcamento_total=solicitacao.orcamento_total,
            dias=dias,
            criado_em=self._relogio.agora(),
        )
        roteiro.narrativa = self._narrativa.narrar(
            destino=destino.nome,
            perfil=solicitacao.perfil.value,
            dias=[", ".join(a.nome for a in d.atividades) or "dia livre" for d in dias],
        )

        # salva primeiro e só depois publica o evento
        self._repo.salvar(roteiro)
        self._barramento.publicar(
            RoteiroGerado(
                roteiro_id=roteiro.id,
                usuario_id=roteiro.usuario_id,
                destino_nome=roteiro.destino_nome,
                data_inicio=solicitacao.data_inicio,
                data_fim=solicitacao.data_fim,
                total_atividades=roteiro.total_atividades,
            )
        )
        return roteiro

    def obter(self, *, roteiro_id: str, usuario_id: str) -> Roteiro:
        roteiro = self._repo.obter(roteiro_id)
        if not roteiro or not roteiro.pertence_a(usuario_id):
            raise NaoEncontrado("Roteiro não encontrado")
        return roteiro

    def listar(self, usuario_id: str) -> list[Roteiro]:
        return self._repo.do_usuario(usuario_id)

    # --- contrato ConsultaRoteiros (usado pelo módulo Reservas) ---
    def obter_resumo(self, *, roteiro_id: str, usuario_id: str) -> RoteiroResumoDTO:
        roteiro = self.obter(roteiro_id=roteiro_id, usuario_id=usuario_id)
        destino = self._destinos.obter_destino(roteiro.destino_id)
        return RoteiroResumoDTO(
            roteiro_id=roteiro.id,
            usuario_id=roteiro.usuario_id,
            destino_nome=roteiro.destino_nome,
            coordenada_destino=destino.coordenada,
            data_inicio=roteiro.dias[0].data,
            data_fim=roteiro.dias[-1].data,
        )

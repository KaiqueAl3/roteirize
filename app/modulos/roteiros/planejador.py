"""Planejador de roteiros.

Não faz chamada externa: recebe os pontos, a previsão e uma função de
deslocamento e devolve os dias. Por isso dá para testar sem rede.

Heurística gulosa, dia a dia:
  pontuação = 0,6 * afinidade(perfil, categoria) + 0,4 * (avaliação / 5)
  - dia de chuva e local ao ar livre: pontuação * 0,3
  - tempestade e local ao ar livre: fica fora do dia
  - o próximo ponto é o de maior (pontuação - 0,01 * minutos de deslocamento)
  - respeita 09:00-18:00 e o orçamento do dia (total / número de dias)
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Callable

from app.compartilhado.tipos import Coordenada, Dinheiro
from app.modulos.destinos.api import CategoriaPOI, PontoInteresseDTO
from app.modulos.roteiros.api import PerfilViajante
from app.modulos.roteiros.dominio import Atividade, DiaRoteiro, SolicitacaoRoteiro
from app.modulos.roteiros.portas import CondicaoClima, PrevisaoDiaria

TempoDeslocamento = Callable[[Coordenada, Coordenada], int]

C = CategoriaPOI
AFINIDADE: dict[PerfilViajante, dict[CategoriaPOI, float]] = {
    PerfilViajante.AVENTURA: {C.AVENTURA: 1.0, C.NATUREZA: 0.9, C.PRAIA: 0.6, C.CULTURA: 0.3, C.GASTRONOMIA: 0.3, C.ENTRETENIMENTO: 0.4, C.COMPRAS: 0.1},
    PerfilViajante.CULTURAL: {C.CULTURA: 1.0, C.GASTRONOMIA: 0.6, C.ENTRETENIMENTO: 0.5, C.NATUREZA: 0.4, C.COMPRAS: 0.3, C.PRAIA: 0.2, C.AVENTURA: 0.2},
    PerfilViajante.GASTRONOMICO: {C.GASTRONOMIA: 1.0, C.CULTURA: 0.5, C.COMPRAS: 0.5, C.ENTRETENIMENTO: 0.4, C.NATUREZA: 0.3, C.PRAIA: 0.3, C.AVENTURA: 0.1},
    PerfilViajante.RELAXAMENTO: {C.PRAIA: 1.0, C.NATUREZA: 0.8, C.GASTRONOMIA: 0.6, C.COMPRAS: 0.4, C.CULTURA: 0.3, C.ENTRETENIMENTO: 0.3, C.AVENTURA: 0.1},
    PerfilViajante.FAMILIA: {C.ENTRETENIMENTO: 1.0, C.NATUREZA: 0.7, C.PRAIA: 0.7, C.CULTURA: 0.5, C.GASTRONOMIA: 0.5, C.COMPRAS: 0.4, C.AVENTURA: 0.3},
}

INICIO_DIA = time(9, 0)
FIM_DIA = time(18, 0)
MAX_ATIVIDADES_DIA = 5


@dataclass(frozen=True)
class _Candidato:
    ponto: PontoInteresseDTO
    pontuacao: float
    motivo: str


class PlanejadorRoteiros:
    def planejar(
        self,
        *,
        solicitacao: SolicitacaoRoteiro,
        pontos: list[PontoInteresseDTO],
        previsoes: list[PrevisaoDiaria],
        tempo_deslocamento: TempoDeslocamento,
    ) -> tuple[DiaRoteiro, ...]:
        clima_por_dia = {p.data: p.condicao for p in previsoes}
        orcamento_dia = solicitacao.orcamento_total.dividir(solicitacao.quantidade_dias)
        usados: set[str] = set()
        dias: list[DiaRoteiro] = []

        for i in range(solicitacao.quantidade_dias):
            data = solicitacao.data_inicio + timedelta(days=i)
            clima = clima_por_dia.get(data, CondicaoClima.NUBLADO)
            candidatos = [
                c for c in (self._avaliar(p, solicitacao.perfil, clima) for p in pontos if p.id not in usados) if c
            ]
            atividades = self._montar_dia(data, candidatos, orcamento_dia, tempo_deslocamento)
            usados.update(a.ponto_id for a in atividades)
            dias.append(DiaRoteiro(data=data, clima=clima, atividades=tuple(atividades)))
        return tuple(dias)

    @staticmethod
    def _avaliar(ponto: PontoInteresseDTO, perfil: PerfilViajante, clima: CondicaoClima) -> _Candidato | None:
        afinidade = AFINIDADE[perfil].get(ponto.categoria, 0.2)
        pontuacao = 0.6 * afinidade + 0.4 * (ponto.avaliacao / 5)
        motivo = f"combina com o perfil {perfil.value}" if afinidade >= 0.8 else "bem avaliado"
        if not ponto.ambiente_coberto:
            if clima is CondicaoClima.TEMPESTADE:
                return None
            if clima is CondicaoClima.CHUVOSO:
                pontuacao *= 0.3
        elif clima in (CondicaoClima.CHUVOSO, CondicaoClima.TEMPESTADE):
            motivo += "; local coberto, ideal para dia de chuva"
        return _Candidato(ponto, pontuacao, motivo)

    @staticmethod
    def _montar_dia(
        data: date,
        candidatos: list[_Candidato],
        orcamento_dia: Dinheiro,
        tempo_deslocamento: TempoDeslocamento,
    ) -> list[Atividade]:
        relogio = datetime.combine(data, INICIO_DIA)
        limite = datetime.combine(data, FIM_DIA)
        gasto = Dinheiro(0)
        posicao: Coordenada | None = None
        atividades: list[Atividade] = []
        restantes = sorted(candidatos, key=lambda c: c.pontuacao, reverse=True)

        while restantes and len(atividades) < MAX_ATIVIDADES_DIA:
            melhor: tuple[float, _Candidato, int] | None = None
            for cand in restantes:
                desloc = 0 if posicao is None else tempo_deslocamento(posicao, cand.ponto.coordenada)
                termino = relogio + timedelta(minutes=desloc + cand.ponto.duracao_media_min)
                if termino > limite or not (gasto + cand.ponto.custo_estimado) <= orcamento_dia:
                    continue
                valor = cand.pontuacao - 0.01 * desloc
                if melhor is None or valor > melhor[0]:
                    melhor = (valor, cand, desloc)
            if melhor is None:
                break
            _, escolhido, desloc = melhor
            inicio = relogio + timedelta(minutes=desloc)
            fim = inicio + timedelta(minutes=escolhido.ponto.duracao_media_min)
            atividades.append(
                Atividade(
                    ponto_id=escolhido.ponto.id,
                    nome=escolhido.ponto.nome,
                    categoria=escolhido.ponto.categoria,
                    inicio=inicio.time(),
                    fim=fim.time(),
                    deslocamento_min=desloc,
                    custo=escolhido.ponto.custo_estimado,
                    motivo=escolhido.motivo,
                )
            )
            gasto = gasto + escolhido.ponto.custo_estimado
            relogio, posicao = fim, escolhido.ponto.coordenada
            restantes.remove(escolhido)
        return atividades

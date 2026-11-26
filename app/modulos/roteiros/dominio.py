"""Domínio do módulo Roteiros (sem framework e sem I/O)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, time

from app.compartilhado.erros import RegraViolada
from app.compartilhado.tipos import ZERO, Dinheiro
from app.modulos.destinos.api import CategoriaPOI
from app.modulos.roteiros.api import PerfilViajante
from app.modulos.roteiros.portas import CondicaoClima

MAX_DIAS = 14


@dataclass(frozen=True, kw_only=True)
class SolicitacaoRoteiro:
    """Dados para gerar um roteiro.

    kw_only=True obriga a passar os campos pelo nome. Com parâmetros
    posicionais dava para trocar data_inicio e data_fim sem nenhum erro
    (conascência de posição -> nome, ver test_roteiros.py).
    """

    usuario_id: str
    destino_id: str
    data_inicio: date
    data_fim: date
    orcamento_total: Dinheiro
    perfil: PerfilViajante

    def __post_init__(self) -> None:
        if self.data_fim < self.data_inicio:
            raise RegraViolada("A data final deve ser igual ou posterior à inicial")
        if self.quantidade_dias > MAX_DIAS:
            raise RegraViolada(f"Roteiros de no máximo {MAX_DIAS} dias")
        if self.orcamento_total <= ZERO:
            raise RegraViolada("Orçamento deve ser positivo")

    @property
    def quantidade_dias(self) -> int:
        return (self.data_fim - self.data_inicio).days + 1


@dataclass(frozen=True, kw_only=True)
class Atividade:
    ponto_id: str
    nome: str
    categoria: CategoriaPOI
    inicio: time
    fim: time
    deslocamento_min: int
    custo: Dinheiro
    motivo: str


@dataclass(frozen=True, kw_only=True)
class DiaRoteiro:
    data: date
    clima: CondicaoClima
    atividades: tuple[Atividade, ...]

    @property
    def custo(self) -> Dinheiro:
        total = ZERO
        for atividade in self.atividades:
            total = total + atividade.custo
        return total


@dataclass(kw_only=True)
class Roteiro:
    """Roteiro gerado. Guarda o destino só pelo id."""

    id: str
    usuario_id: str
    destino_id: str
    destino_nome: str
    perfil: PerfilViajante
    orcamento_total: Dinheiro
    dias: tuple[DiaRoteiro, ...]
    criado_em: datetime
    narrativa: str = field(default="")

    @property
    def custo_total(self) -> Dinheiro:
        total = ZERO
        for dia in self.dias:
            total = total + dia.custo
        return total

    @property
    def total_atividades(self) -> int:
        return sum(len(d.atividades) for d in self.dias)

    def pertence_a(self, usuario_id: str) -> bool:
        return self.usuario_id == usuario_id

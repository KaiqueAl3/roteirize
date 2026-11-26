from __future__ import annotations

from typing import Protocol

from app.modulos.roteiros.dominio import Roteiro


class RepositorioRoteiros(Protocol):
    def salvar(self, roteiro: Roteiro) -> None: ...

    def obter(self, roteiro_id: str) -> Roteiro | None: ...

    def do_usuario(self, usuario_id: str) -> list[Roteiro]: ...


class RepositorioRoteirosEmMemoria:
    """Repositório em memória (no lugar do PostgreSQL)."""

    def __init__(self) -> None:
        self._dados: dict[str, Roteiro] = {}

    def salvar(self, roteiro: Roteiro) -> None:
        self._dados[roteiro.id] = roteiro

    def obter(self, roteiro_id: str) -> Roteiro | None:
        return self._dados.get(roteiro_id)

    def do_usuario(self, usuario_id: str) -> list[Roteiro]:
        return [r for r in self._dados.values() if r.usuario_id == usuario_id]

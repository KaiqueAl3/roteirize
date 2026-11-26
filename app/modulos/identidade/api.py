"""Contrato público do módulo Identidade.

Outros módulos só importam este arquivo (ver tests/test_arquitetura.py).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, kw_only=True)
class ContatoUsuario:
    usuario_id: str
    nome: str
    email: str


class ServicoAutenticacao(Protocol):
    def autenticar_token(self, token: str) -> str:
        """Retorna o usuario_id dono do token ou lança NaoAutorizado."""
        ...


class ConsultaUsuarios(Protocol):
    def obter_contato(self, usuario_id: str) -> ContatoUsuario: ...

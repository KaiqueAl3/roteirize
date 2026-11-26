from __future__ import annotations

import secrets

from app.compartilhado.erros import NaoAutorizado, NaoEncontrado, RegraViolada
from app.compartilhado.tipos import novo_id
from app.modulos.identidade.api import ContatoUsuario
from app.modulos.identidade.dominio import Usuario


class ServicoIdentidade:
    """Implementa ServicoAutenticacao e ConsultaUsuarios."""

    def __init__(self) -> None:
        self._por_id: dict[str, Usuario] = {}
        self._por_email: dict[str, str] = {}
        self._tokens: dict[str, str] = {}

    def cadastrar(self, *, nome: str, email: str, senha: str) -> ContatoUsuario:
        if email.lower() in self._por_email:
            raise RegraViolada("E-mail já cadastrado")
        usuario = Usuario.novo(id=novo_id("usr"), nome=nome, email=email, senha=senha)
        self._por_id[usuario.id] = usuario
        self._por_email[usuario.email] = usuario.id
        return self._contato(usuario)

    def entrar(self, *, email: str, senha: str) -> str:
        usuario_id = self._por_email.get(email.lower())
        if not usuario_id or not self._por_id[usuario_id].senha_confere(senha):
            raise NaoAutorizado("Credenciais inválidas")
        token = secrets.token_urlsafe(24)
        self._tokens[token] = usuario_id
        return token

    # --- contrato ServicoAutenticacao ---
    def autenticar_token(self, token: str) -> str:
        try:
            return self._tokens[token]
        except KeyError:
            raise NaoAutorizado("Token inválido") from None

    # --- contrato ConsultaUsuarios ---
    def obter_contato(self, usuario_id: str) -> ContatoUsuario:
        usuario = self._por_id.get(usuario_id)
        if not usuario:
            raise NaoEncontrado("Usuário não encontrado")
        return self._contato(usuario)

    @staticmethod
    def _contato(usuario: Usuario) -> ContatoUsuario:
        return ContatoUsuario(usuario_id=usuario.id, nome=usuario.nome, email=usuario.email)

from __future__ import annotations

import hashlib
import hmac
import re
import secrets
from dataclasses import dataclass

from app.compartilhado.erros import RegraViolada

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_ITERACOES = 120_000


def hash_senha(senha: str, sal: bytes) -> str:
    """Hash da senha. Cadastro e login precisam usar o mesmo algoritmo,
    por isso ele fica só aqui (conascência de algoritmo em um ponto só).
    """
    return hashlib.pbkdf2_hmac("sha256", senha.encode(), sal, _ITERACOES).hex()


@dataclass(kw_only=True)
class Usuario:
    id: str
    nome: str
    email: str
    sal: bytes
    senha_hash: str

    @classmethod
    def novo(cls, *, id: str, nome: str, email: str, senha: str) -> "Usuario":
        if not _EMAIL.match(email):
            raise RegraViolada("E-mail inválido")
        if len(senha) < 8:
            raise RegraViolada("A senha deve ter pelo menos 8 caracteres")
        sal = secrets.token_bytes(16)
        return cls(id=id, nome=nome.strip(), email=email.lower(), sal=sal, senha_hash=hash_senha(senha, sal))

    def senha_confere(self, senha: str) -> bool:
        return hmac.compare_digest(self.senha_hash, hash_senha(senha, self.sal))

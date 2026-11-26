"""Erros de negócio. O main.py converte cada um para o status HTTP certo,
então os módulos não precisam saber nada de HTTP."""


class ErroDominio(Exception):
    """Base de todos os erros de negócio."""


class NaoEncontrado(ErroDominio):
    pass


class RegraViolada(ErroDominio):
    pass


class NaoAutorizado(ErroDominio):
    pass


class IntegracaoIndisponivel(ErroDominio):
    """Um sistema externo falhou e não havia alternativa (fallback)."""

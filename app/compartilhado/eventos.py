"""Eventos de domínio e barramento de eventos.

Quem publica só conhece a classe do evento, não quem vai consumir.
No protótipo o barramento é em memória; em produção a ideia é trocar por
RabbitMQ implementando o mesmo protocolo BarramentoEventos.
"""
from __future__ import annotations

import logging
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Callable, Protocol, TypeVar
from uuid import uuid4

log = logging.getLogger("roteirize.eventos")


@dataclass(frozen=True, kw_only=True)
class EventoDominio:
    id_evento: str = field(default_factory=lambda: uuid4().hex)
    ocorrido_em: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


E = TypeVar("E", bound=EventoDominio)


class BarramentoEventos(Protocol):
    def publicar(self, evento: EventoDominio) -> None: ...

    def assinar(self, tipo: type[E], manipulador: Callable[[E], None]) -> None: ...


class BarramentoEmMemoria:
    """Barramento em memória.

    Com assincrono=True cada assinante roda em uma thread do pool, então quem
    publica não fica esperando. Se um assinante falhar, o erro vai para o log
    e não desfaz a operação de quem publicou.
    """

    def __init__(self, assincrono: bool = True, trabalhadores: int = 4) -> None:
        self._assinantes: dict[type, list[Callable]] = {}
        self._pool = ThreadPoolExecutor(max_workers=trabalhadores) if assincrono else None
        self._pendentes: list[Future] = []
        self.falhas: list[tuple[str, str]] = []

    def assinar(self, tipo: type[E], manipulador: Callable[[E], None]) -> None:
        self._assinantes.setdefault(tipo, []).append(manipulador)

    def publicar(self, evento: EventoDominio) -> None:
        for tipo, manipuladores in list(self._assinantes.items()):
            if isinstance(evento, tipo):
                for manipulador in manipuladores:
                    if self._pool:
                        self._pendentes.append(self._pool.submit(self._entregar, manipulador, evento))
                    else:
                        self._entregar(manipulador, evento)

    def _entregar(self, manipulador: Callable, evento: EventoDominio) -> None:
        try:
            manipulador(evento)
        except Exception as erro:  # noqa: BLE001 (falha do assinante não pode subir)
            nome = getattr(manipulador, "__qualname__", repr(manipulador))
            self.falhas.append((type(evento).__name__, nome))
            log.exception("Assinante %s falhou ao tratar %s: %s", nome, type(evento).__name__, erro)

    def aguardar_entregas(self) -> None:
        """Espera os assinantes terminarem (usado nos testes)."""
        pendentes, self._pendentes = self._pendentes, []
        for futuro in pendentes:
            futuro.result()

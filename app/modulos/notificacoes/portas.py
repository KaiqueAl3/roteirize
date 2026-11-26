from __future__ import annotations

from typing import Protocol


class CanalNotificacao(Protocol):
    """Canal de envio (e-mail, push, WhatsApp...)."""

    def enviar(self, *, destinatario: str, assunto: str, corpo: str) -> None: ...

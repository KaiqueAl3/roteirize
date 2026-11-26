"""Canal de teste: só escreve no log e guarda as mensagens em memória."""
from __future__ import annotations

import logging
import threading

log = logging.getLogger("roteirize.notificacao")


class CanalConsole:
    def __init__(self) -> None:
        self.enviadas: list[dict] = []
        self._trava = threading.Lock()

    def enviar(self, *, destinatario: str, assunto: str, corpo: str) -> None:
        with self._trava:
            self.enviadas.append({"para": destinatario, "assunto": assunto, "corpo": corpo})
        log.info("[notificação] para=%s assunto=%s", destinatario, assunto)

"""Adaptador para um LLM com API no formato chat completions."""
from __future__ import annotations

import httpx


class NarrativaLLM:
    def __init__(self, url: str, chave_api: str, modelo: str, cliente: httpx.Client | None = None) -> None:
        self._url, self._chave, self._modelo = url, chave_api, modelo
        self._cliente = cliente or httpx.Client(timeout=8.0)

    def narrar(self, *, destino: str, perfil: str, dias: list[str]) -> str:
        programacao = "\n".join(f"Dia {i}: {d}" for i, d in enumerate(dias, 1))
        resposta = self._cliente.post(
            self._url,
            headers={"Authorization": f"Bearer {self._chave}"},
            json={
                "model": self._modelo,
                "max_tokens": 300,
                "messages": [
                    {"role": "system", "content": "Você é um guia de turismo brasileiro. Seja breve e acolhedor."},
                    {"role": "user", "content": f"Apresente este roteiro em {destino} (perfil {perfil}):\n{programacao}"},
                ],
            },
        )
        resposta.raise_for_status()
        return resposta.json()["choices"][0]["message"]["content"].strip()

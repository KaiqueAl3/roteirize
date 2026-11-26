"""Texto fixo, usado quando a IA não responde."""
from __future__ import annotations


class NarrativaModeloTexto:
    def narrar(self, *, destino: str, perfil: str, dias: list[str]) -> str:
        linhas = [f"Roteiro de {len(dias)} dia(s) em {destino}, pensado para o perfil {perfil}."]
        linhas += [f"Dia {i}: {d}." for i, d in enumerate(dias, 1)]
        return " ".join(linhas)

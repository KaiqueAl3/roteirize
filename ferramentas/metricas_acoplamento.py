"""Lê os imports do código, monta o grafo entre módulos e calcula as
métricas de acoplamento (Richards e Ford, baseadas em Robert C. Martin):

  Ca  acoplamento aferente: quantos módulos dependem deste
  Ce  acoplamento eferente: de quantos módulos este depende
  I   instabilidade = Ce / (Ca + Ce)
  A   abstração = classes Protocol / total de classes
  D   distância da sequência principal = |A + I - 1|

Uso: python -m ferramentas.metricas_acoplamento [--dot saida.dot]
"""
from __future__ import annotations

import argparse
import ast
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
APP = RAIZ / "app"


@dataclass(frozen=True)
class Importacao:
    arquivo: Path
    origem: str  # componente de quem importa (ex.: "roteiros")
    alvo_modulo: str  # caminho python importado (ex.: "app.modulos.destinos.api")


def componente_de(caminho_python: str) -> str | None:
    """Mapeia 'app.modulos.roteiros.servico' -> 'roteiros', 'app.integracoes.x' -> 'integracoes'."""
    partes = caminho_python.split(".")
    if partes[:2] == ["app", "modulos"] and len(partes) >= 3:
        return partes[2]
    if partes[:2] == ["app", "integracoes"]:
        return "integracoes"
    if partes[:2] == ["app", "compartilhado"]:
        return "compartilhado"
    if partes[:2] in (["app", "container"], ["app", "main"]):
        return "raiz_composicao"
    return None


def caminho_python(arquivo: Path) -> str:
    rel = arquivo.relative_to(RAIZ).with_suffix("")
    return ".".join(p for p in rel.parts if p != "__init__")


def listar_importacoes() -> list[Importacao]:
    resultado = []
    for arquivo in APP.rglob("*.py"):
        origem = componente_de(caminho_python(arquivo))
        arvore = ast.parse(arquivo.read_text(encoding="utf-8"))
        for no in ast.walk(arvore):
            if isinstance(no, ast.ImportFrom) and no.module:
                resultado.append(Importacao(arquivo, origem, no.module))
            elif isinstance(no, ast.Import):
                resultado.extend(Importacao(arquivo, origem, n.name) for n in no.names)
    return resultado


def grafo_componentes(incluir_raiz: bool = False) -> dict[str, set[str]]:
    grafo: dict[str, set[str]] = defaultdict(set)
    for imp in listar_importacoes():
        alvo = componente_de(imp.alvo_modulo)
        if not alvo or not imp.origem or alvo == imp.origem:
            continue
        if not incluir_raiz and "raiz_composicao" in (imp.origem, alvo):
            continue
        grafo[imp.origem].add(alvo)
        grafo.setdefault(alvo, set())
    return dict(grafo)


def abstracao(componente: str) -> float:
    pasta = APP / "modulos" / componente if (APP / "modulos" / componente).exists() else APP / componente
    total = abstratas = 0
    for arquivo in pasta.rglob("*.py"):
        for no in ast.walk(ast.parse(arquivo.read_text(encoding="utf-8"))):
            if isinstance(no, ast.ClassDef):
                total += 1
                if any(getattr(b, "id", getattr(b, "attr", "")) == "Protocol" for b in no.bases):
                    abstratas += 1
    return abstratas / total if total else 0.0


def metricas() -> list[dict]:
    grafo = grafo_componentes()
    linhas = []
    for comp in sorted(grafo):
        ce = len(grafo[comp])
        ca = sum(1 for outro, deps in grafo.items() if comp in deps)
        i = ce / (ca + ce) if (ca + ce) else 0.0
        a = abstracao(comp)
        linhas.append({"componente": comp, "Ca": ca, "Ce": ce, "I": round(i, 2), "A": round(a, 2), "D": round(abs(a + i - 1), 2)})
    return linhas


def encontrar_ciclos(grafo: dict[str, set[str]]) -> list[list[str]]:
    ciclos, caminho, visitando, visitados = [], [], set(), set()

    def dfs(n: str) -> None:
        visitando.add(n)
        caminho.append(n)
        for v in grafo.get(n, ()):
            if v in visitando:
                ciclos.append(caminho[caminho.index(v):] + [v])
            elif v not in visitados:
                dfs(v)
        caminho.pop()
        visitando.discard(n)
        visitados.add(n)

    for no in list(grafo):
        if no not in visitados:
            dfs(no)
    return ciclos


def gerar_dot(grafo: dict[str, set[str]]) -> str:
    linhas = ['digraph G {', '  rankdir=LR; node [shape=box, style="rounded,filled", fillcolor="#EAF2FB", fontname="Helvetica"];']
    for origem, alvos in sorted(grafo.items()):
        for alvo in sorted(alvos):
            linhas.append(f'  "{origem}" -> "{alvo}";')
    linhas.append("}")
    return "\n".join(linhas)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dot", help="grava o grafo de dependências em formato Graphviz")
    args = parser.parse_args()
    print(f"{'componente':<16}{'Ca':>4}{'Ce':>4}{'I':>7}{'A':>7}{'D':>7}")
    for m in metricas():
        print(f"{m['componente']:<16}{m['Ca']:>4}{m['Ce']:>4}{m['I']:>7.2f}{m['A']:>7.2f}{m['D']:>7.2f}")
    print("ciclos:", encontrar_ciclos(grafo_componentes()) or "nenhum")
    if args.dot:
        Path(args.dot).write_text(gerar_dot(grafo_componentes()), encoding="utf-8")

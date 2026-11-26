"""Testes de arquitetura (fitness functions).

Não testam regra de negócio, testam se o código continua respeitando as
decisões do documento. Se alguém importar algo interno de outro módulo,
o teste falha.
"""
from __future__ import annotations

from ferramentas.metricas_acoplamento import (
    componente_de,
    encontrar_ciclos,
    grafo_componentes,
    listar_importacoes,
)

MODULOS = {"identidade", "destinos", "roteiros", "reservas", "notificacoes"}
ARQUIVOS_DE_NUCLEO = {"dominio.py", "planejador.py", "api.py", "portas.py"}
FRAMEWORKS = ("fastapi", "pydantic", "httpx", "starlette")


def test_modulo_so_acessa_outro_modulo_pelo_contrato_publico():
    """ADR-005: dependências entre módulos só via `api.py` (encapsulamento)."""
    violacoes = [
        f"{i.arquivo.name} ({i.origem}) -> {i.alvo_modulo}"
        for i in listar_importacoes()
        if i.origem in MODULOS
        and componente_de(i.alvo_modulo) in MODULOS
        and componente_de(i.alvo_modulo) != i.origem
        and not i.alvo_modulo.endswith(".api")
    ]
    assert not violacoes, violacoes


def test_modulos_de_negocio_nao_conhecem_integracoes_concretas():
    """ADR-002: o negócio depende das portas, não dos adaptadores."""
    violacoes = [
        f"{i.arquivo} -> {i.alvo_modulo}"
        for i in listar_importacoes()
        if i.origem in MODULOS and componente_de(i.alvo_modulo) in {"integracoes", "raiz_composicao"}
    ]
    assert not violacoes, violacoes


def test_integracoes_so_dependem_de_portas_e_contratos():
    """Adaptadores implementam portas; não podem usar serviços/repositórios internos."""
    violacoes = [
        f"{i.arquivo.name} -> {i.alvo_modulo}"
        for i in listar_importacoes()
        if i.origem == "integracoes"
        and componente_de(i.alvo_modulo) in MODULOS
        and not i.alvo_modulo.endswith((".portas", ".api"))
    ]
    assert not violacoes, violacoes


def test_nucleo_de_dominio_independe_de_framework():
    """Domínio, contratos e portas não importam framework web nem cliente HTTP."""
    violacoes = [
        f"{i.arquivo} -> {i.alvo_modulo}"
        for i in listar_importacoes()
        if i.origem in MODULOS and i.arquivo.name in ARQUIVOS_DE_NUCLEO and i.alvo_modulo.startswith(FRAMEWORKS)
    ]
    assert not violacoes, violacoes


def test_nucleo_compartilhado_nao_depende_de_ninguem():
    grafo = grafo_componentes()
    assert grafo.get("compartilhado", set()) == set()


def test_grafo_de_modulos_e_aciclico():
    assert encontrar_ciclos(grafo_componentes()) == []

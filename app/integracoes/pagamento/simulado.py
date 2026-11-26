"""Pagamento simulado. A mesma chave de idempotência devolve o mesmo
resultado sem cobrar de novo. Recusa valores acima do limite.
"""
from __future__ import annotations

from app.compartilhado.tipos import Dinheiro, novo_id
from app.modulos.reservas.portas import ResultadoPagamento


class PagamentoSimulado:
    def __init__(self, limite: Dinheiro = Dinheiro.de_reais(10_000)) -> None:
        self._limite = limite
        self._processados: dict[str, ResultadoPagamento] = {}
        self.cobrancas_efetivas = 0

    def cobrar(self, *, chave_idempotencia: str, valor: Dinheiro, descricao: str) -> ResultadoPagamento:
        if chave_idempotencia in self._processados:
            return self._processados[chave_idempotencia]
        if self._limite < valor:
            resultado = ResultadoPagamento(aprovado=False, transacao_id=None, motivo="limite do cartão excedido")
        else:
            self.cobrancas_efetivas += 1
            resultado = ResultadoPagamento(aprovado=True, transacao_id=novo_id("txn"))
        self._processados[chave_idempotencia] = resultado
        return resultado

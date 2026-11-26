# ADR-004: Cache, circuit breaker e fallback nas integrações

Status: aceita

## Decisão
Cada integração crítica é envolvida por um decorador que implementa a mesma porta e adiciona: cache com TTL (clima 3 h, pontos 24 h), disjuntor (abre após N falhas seguidas) e alternativa local (clima climatológico, base local de pontos, estimativa de rota, texto-modelo no lugar da IA). Pagamento e hospedagem **não** têm fallback: nesses casos falhar explicitamente é o comportamento correto.

## Consequências
- Ganho: indisponibilidade de terceiros degrada a qualidade do roteiro, mas não derruba o sistema.
- Ganho: menor custo com APIs pagas.
- Custo: dados podem ficar até um TTL desatualizados.

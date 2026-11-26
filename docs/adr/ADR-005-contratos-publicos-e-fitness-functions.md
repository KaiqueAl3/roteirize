# ADR-005: Contrato público por módulo e fitness functions

Status: aceita

## Decisão
Cada módulo expõe somente `api.py` (DTOs imutáveis, Protocols e eventos). Outro módulo só pode importar esse arquivo. Regras verificadas automaticamente em `tests/test_arquitetura.py`:
1. módulo → outro módulo apenas via `api.py`;
2. módulos de negócio não importam `integracoes` nem `container`;
3. integrações só importam `portas`/`api`;
4. domínio, contratos e portas não importam framework (FastAPI, pydantic, httpx);
5. núcleo compartilhado não depende de nenhum módulo;
6. grafo de módulos acíclico.

## Consequências
- Ganho: A arquitetura não se degrada silenciosamente: violar uma regra quebra o build.
- Custo: exige disciplina para manter `api.py` pequeno e estável.

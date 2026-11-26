# Roteirize

Trabalho de Arquitetura de Software (Uni-FACEF, 6º semestre, Prof. Carlos Alberto Lucas).

Equipe: Kaique Alencar Braga Silva e João Gabriel Martins.

Sistema 13: aplicação de turismo e roteiros inteligentes com integrações externas. O usuário informa destino, datas, orçamento e perfil de viagem e o sistema monta um roteiro dia a dia, levando em conta o clima e o tempo de deslocamento. Depois dá para reservar a hospedagem e pagar.

O documento com toda a análise (coesão, acoplamento e conascência) está em `docs/Roteirize_Documento_Arquitetural.pdf`.

## Arquitetura

Monólito modular dividido por domínio, com portas e adaptadores dentro de cada módulo e eventos para a comunicação entre módulos. As decisões estão em `docs/adr`.

```
app/
  compartilhado/   tipos usados por todos (Dinheiro, Coordenada, Relogio), eventos e erros
  modulos/
    identidade/    cadastro, login e token
    destinos/      destinos e pontos turísticos
    roteiros/      planejador de roteiros
    reservas/      hospedagem e pagamento
    notificacoes/  reage aos eventos e avisa o usuário
  integracoes/     adaptadores das APIs externas (real e simulado) e resiliencia.py
  container.py     monta a aplicação e injeta as dependências
  main.py          API FastAPI
ferramentas/       script das métricas de acoplamento e do diagrama de sequência
tests/             testes de negócio e de arquitetura
docs/              documento, ADRs e diagramas
```

Cada módulo tem a mesma estrutura: `api.py` (o que outros módulos podem usar), `portas.py` (o que ele precisa de fora), `dominio.py`, `servico.py` e `rotas.py`.

## Como rodar

```bash
python -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload    # abrir http://localhost:8000/docs
pytest                           # 30 testes
python -m ferramentas.metricas_acoplamento
```

Por padrão as integrações rodam simuladas, então não precisa de chave de API. Para usar as APIs reais: `ROTEIRIZE_MODO=real` com `OPENWEATHER_KEY`, `OPENTRIPMAP_KEY`, `LLM_URL` e `LLM_KEY`.

## Testando pela API

1. `POST /auth/cadastro` e depois `POST /auth/login`. Copiar o token e colar em **Authorize** (`Bearer <token>`).
2. `GET /destinos` (rio-de-janeiro, gramado, capitolio).
3. `POST /roteiros` com, por exemplo:
   `{"destino_id": "gramado", "data_inicio": "2027-01-15", "data_fim": "2027-01-17", "orcamento_reais": 1200, "perfil": "gastronomico"}`
4. `GET /reservas/ofertas/{roteiro_id}` e depois `POST /reservas` com uma das ofertas.
5. No terminal aparecem as mensagens `[notificação]` enviadas pelos eventos.

## Métricas de acoplamento

| componente | Ca | Ce | I | A | D |
|---|---|---|---|---|---|
| compartilhado | 6 | 0 | 0,00 | 0,17 | 0,83 |
| destinos | 2 | 1 | 0,33 | 0,33 | 0,33 |
| identidade | 1 | 1 | 0,50 | 0,29 | 0,21 |
| roteiros | 3 | 2 | 0,40 | 0,26 | 0,34 |
| reservas | 2 | 2 | 0,50 | 0,18 | 0,32 |
| notificacoes | 0 | 4 | 1,00 | 0,50 | 0,50 |
| integracoes | 0 | 4 | 1,00 | 0,00 | 0,00 |

Não há ciclos entre os módulos. A explicação dos números está na seção 6 do documento.

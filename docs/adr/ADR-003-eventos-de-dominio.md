# ADR-003: Eventos de domínio para comunicação lateral

Status: aceita

## Contexto
Ao gerar um roteiro ou confirmar uma reserva o usuário deve ser notificado. Chamar o módulo de notificações diretamente criaria dependência de Roteiros e Reservas em Notificações e acoplaria o tempo de resposta (e as falhas) do envio de e-mail ao fluxo principal.

## Decisão
Roteiros e Reservas publicam eventos (`RoteiroGerado`, `ReservaConfirmada`, `ReservaNaoConcluida`) num `BarramentoEventos`. Notificações assina. O barramento em memória entrega de forma assíncrona e isola falhas; em produção é substituído por um broker (RabbitMQ/SQS) que implementa o mesmo protocolo.

## Consequências
- Ganho: publicador não conhece consumidores; novos consumidores (ex.: analytics) entram sem alterar quem publica.
- Ganho: reduz conascência temporal: o roteiro é salvo mesmo se o e-mail falhar.
- Custo: consistência eventual e depuração mais difícil (fluxo não é linear).

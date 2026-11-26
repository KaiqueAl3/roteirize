# ADR-001: Monólito modular particionado por domínio

Status: aceita

## Contexto
Aplicação de turismo com 5 capacidades de negócio e muitas integrações externas. Equipe de 2 pessoas, prazo curto, um único banco de dados é aceitável no início. Características prioritárias: integrabilidade, tolerância a falhas de terceiros, evolutividade e manutenibilidade.

## Decisão
Monólito modular com particionamento por **domínio** (identidade, destinos, roteiros, reservas, notificações), e não por camada técnica (controllers/services/repositories).

## Alternativas consideradas
- **Camadas (layered):** simples, mas particionamento técnico espalha cada mudança de negócio por todas as camadas (baixa coesão por funcionalidade).
- **Microsserviços:** escalabilidade e implantação independentes, mas custo operacional (rede, observabilidade, consistência eventual, vários bancos) alto demais para o tamanho atual, e a granularidade seria um palpite antes de conhecer a carga real.

## Consequências
- Ganho: um único quantum de implantação: simples de executar, testar e depurar.
- Ganho: fronteiras de módulo já definidas e verificadas por testes: extrair um módulo para serviço é uma evolução planejada, não uma reescrita.
- Custo: escala como um bloco só; falha grave de memória/CPU afeta todos os módulos.

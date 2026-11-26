# ADR-002: Portas e adaptadores (hexagonal) e camada anticorrupção para integrações

Status: aceita

## Contexto
O sistema depende de clima, mapas/pontos turísticos, rotas, IA generativa, hospedagem, pagamento e e-mail. Fornecedores mudam, cobram por chamada e saem do ar.

## Decisão
Cada módulo declara em `portas.py` as interfaces (Protocol) de que precisa, no **seu** vocabulário. Os adaptadores em `app/integracoes/` implementam essas portas e traduzem o vocabulário do fornecedor (códigos da OpenWeather, "kinds" da OpenTripMap) para o do domínio. Só `container.py` conhece os adaptadores.

## Consequências
- Ganho: conascência com o fornecedor fica **local** ao adaptador (trocar OpenWeather por outro serviço muda 1 arquivo).
- Ganho: testes rodam sem rede (adaptadores simulados).
- Custo: mais arquivos e uma indireção a mais por integração.

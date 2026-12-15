# Publicador Shopping C

## Decisões
- Repo: github.com/shoppingcamesa-ops/shoppingc-posts-midia (dono shoppingcamesa-ops; o Mac envia pela conta richardbatistacomunicacao-del, colaboradora). Cópia do publicador da Quintal, sem YouTube. Repo público: mídia e fila precisam de URL pública para a Meta baixar.
- A página e o Instagram vêm do próprio token (GET /me) e são conferidos contra o pino (`PAGINA_NOME_ESPERADO`, `IG_ESPERADO`). Se não bater, não publica nada.
- Fila: `fila/AAAA-MM-DD.json`, escrita por `~/Desktop/SHOPPING-CAMESA/_automacao/editorial/enfileirar.py`. Mídia em `midia/AAAA-MM-DD/`.

## Armadilhas
- Instagram não aceita PNG pela API: o enfileirar converte para JPG.
- O cron grátis do GitHub atrasa. O workflow fica num laço de 5 em 5 min por ~5h45.
- Workflow agendado desliga após 60 dias sem commit. O enfileirar faz commit todo dia.

## Não pode
- Token fora do GitHub Secrets (META_TOKEN). Nunca imprimir resposta crua com token.
- Conteúdo embargado (preço/promoção antes da hora) na fila: ela é pública.
- Enfileirar slot que já foi agendado no Business Suite (duplica).
- Mexer no repo da Quintal.

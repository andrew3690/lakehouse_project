# Lab 6.4 — diagnosticar falhas (30 min, conceitual)

| Erro | Causa provável | O que fazer |
|---|---|---|
| Cluster não sobe | Cota ou falta de capacidade na nuvem, tipo de instância inválido, init script falhando | Ver o event log do cluster, trocar instância, corrigir o init script |
| Conflito de biblioteca | Duas versões do mesmo pacote, biblioteca de cluster contra a do notebook | Fixar versões, usar biblioteca no escopo do notebook, reiniciar o Python (`dbutils.library.restartPython()`) |
| OOM no driver | `collect()`, `toPandas()` ou broadcast grande demais | Evitar trazer dados para o driver, aumentar a memória do driver |
| OOM no executor | Skew ou partições grandes demais | Salting, mais partições, mais memória no executor |

No serverless, os dois primeiros casos praticamente não existem. Mesmo assim, a prova pergunta sobre eles.

# Lab 3.5 — gold e qualidade com Spark Declarative Pipelines (3 h)

## Criar o pipeline

1. **New > ETL pipeline**.
2. Nome: `cert_orders_sdp`. Catálogo padrão `workspace`, schema padrão `cert`.
3. Em *Source code*, escolha **Add existing assets** e aponte para a pasta
   `labs/03_transformacao/lab_3_5_pipeline/transformations` do seu Git folder.
   Comece só com `orders_sdp.sql`; adicione `orders_silver_py.py` no passo 3.
4. Clique em **Run pipeline**.

> Free Edition: só um pipeline ativo por tipo. Por isso a versão Python da silver entra no
> **mesmo** pipeline, com outro nome de tabela.

## Passos

1. No grafo do pipeline, clique em `orders_silver_sdp` → aba **Data quality**: veja quantas linhas
   cada expectation descartou. Os 10 pedidos de preço nulo de cada lote devem sumir da silver.
2. Rode `drop_batch(4)` (célula no notebook `lab_3_5_views_e_comparacao`) e atualize o pipeline.
   A streaming table processa só o lote novo; a materialized view é recalculada.
3. Adicione `transformations/orders_silver_py.py` ao pipeline (`from pyspark import pipelines as dp`,
   `@dp.table`, `@dp.expect_or_drop`) e rode de novo.
4. Abra o notebook `../lab_3_5_views_e_comparacao` para criar a view comum, consultar o event log e
   comparar os quatro objetos.

| Objeto | Guarda dados? | Atualização | Uso típico |
|---|---|---|---|
| View | Não | Recalculada a cada consulta | Lógica leve, segurança, renomear colunas |
| Materialized view | Sim | Refresh, incremental quando possível | Agregações gold para BI |
| Streaming table | Sim | Processa só dados novos (append) | Bronze e silver incrementais |
| Tabela Delta comum | Sim | Escrita explícita (overwrite, merge) | Tabela gold servida a ferramentas de BI |

## Perguntas para fixar

* O que acontece em cada modo de violação (manter e registrar, `DROP ROW`, `FAIL UPDATE`)?
* Por que uma agregação completa fica melhor em materialized view do que em streaming table?

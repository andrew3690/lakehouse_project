-- Databricks notebook source
-- MAGIC %md
-- MAGIC # Lab 2.2 — COPY INTO idempotente (1,5 h)
-- MAGIC
-- MAGIC `COPY INTO` registra quais arquivos já carregou. Rodar de novo não duplica nada.

-- COMMAND ----------

-- Tabela sem colunas: o schema vem do primeiro COPY INTO com mergeSchema
CREATE TABLE IF NOT EXISTS workspace.cert.orders_copy;

-- COMMAND ----------

-- 1a execução: carrega o lote 1
COPY INTO workspace.cert.orders_copy
FROM '/Volumes/workspace/cert/landing/orders'
FILEFORMAT = JSON
FORMAT_OPTIONS ('mergeSchema' = 'true')
COPY_OPTIONS ('mergeSchema' = 'true');

-- COMMAND ----------

-- 2a execução: deve mostrar num_affected_rows = 0
COPY INTO workspace.cert.orders_copy
FROM '/Volumes/workspace/cert/landing/orders'
FILEFORMAT = JSON
FORMAT_OPTIONS ('mergeSchema' = 'true')
COPY_OPTIONS ('mergeSchema' = 'true');

-- COMMAND ----------

SELECT count(*) AS linhas FROM workspace.cert.orders_copy;

-- COMMAND ----------

-- MAGIC %md
-- MAGIC ## Novo lote: `drop_batch(2)`
-- MAGIC As duas células abaixo carregam o gerador e gravam o lote 2 (rode **uma vez só**).

-- COMMAND ----------

-- MAGIC %run ../00_setup/gerador_lib

-- COMMAND ----------

-- MAGIC %python
-- MAGIC drop_batch(2)

-- COMMAND ----------

-- Só o lote novo entra
COPY INTO workspace.cert.orders_copy
FROM '/Volumes/workspace/cert/landing/orders'
FILEFORMAT = JSON
FORMAT_OPTIONS ('mergeSchema' = 'true')
COPY_OPTIONS ('mergeSchema' = 'true');

-- COMMAND ----------

SELECT count(*) AS linhas FROM workspace.cert.orders_copy;

-- COMMAND ----------

-- MAGIC %md
-- MAGIC ## 3. `force = true`: ignora o registro e recarrega tudo (gera duplicatas)

-- COMMAND ----------

COPY INTO workspace.cert.orders_copy
FROM '/Volumes/workspace/cert/landing/orders'
FILEFORMAT = JSON
FORMAT_OPTIONS ('mergeSchema' = 'true')
COPY_OPTIONS ('mergeSchema' = 'true', 'force' = 'true');

-- COMMAND ----------

SELECT o_orderkey, count(*) AS vezes
FROM workspace.cert.orders_copy
GROUP BY o_orderkey
HAVING count(*) > 1
ORDER BY vezes DESC
LIMIT 20;

-- COMMAND ----------

-- MAGIC %md
-- MAGIC ## Perguntas para fixar
-- MAGIC * Por que a tabela pode ser criada sem colunas?
-- MAGIC * Quando COPY INTO deixa de ser a melhor escolha?

-- Databricks notebook source
-- MAGIC %md
-- MAGIC # Lab 3.5 — apoio: novo lote, event log e comparação dos quatro objetos
-- MAGIC
-- MAGIC Antes: crie e rode o pipeline conforme `lab_3_5_pipeline/README.md`.

-- COMMAND ----------

-- MAGIC %md
-- MAGIC ## Passo 1 — expectations pelo event log

-- COMMAND ----------

SELECT timestamp,
       details:flow_progress.data_quality.expectations AS expectations
FROM event_log(TABLE(workspace.cert.orders_silver_sdp))
WHERE event_type = 'flow_progress'
  AND details:flow_progress.data_quality.expectations IS NOT NULL
ORDER BY timestamp DESC;

-- COMMAND ----------

SELECT count(*) AS precos_nulos_na_silver   -- deve ser 0
FROM workspace.cert.orders_silver_sdp
WHERE o_totalprice IS NULL;

-- COMMAND ----------

-- MAGIC %md
-- MAGIC ## Passo 2 — `drop_batch(4)` (rode uma vez) e depois atualize o pipeline na interface

-- COMMAND ----------

-- MAGIC %run ../00_setup/gerador_lib

-- COMMAND ----------

-- MAGIC %python
-- MAGIC drop_batch(4)

-- COMMAND ----------

-- MAGIC %md
-- MAGIC ## Passo 4 — view comum sobre a gold e comparação

-- COMMAND ----------

CREATE OR REPLACE VIEW workspace.cert.v_receita_mensal AS
SELECT mes, receita, round(receita / 1e6, 2) AS receita_milhoes
FROM workspace.cert.receita_mensal;

-- COMMAND ----------

-- Tabela Delta comum (escrita explícita), para comparar
CREATE OR REPLACE TABLE workspace.cert.receita_mensal_tbl AS
SELECT * FROM workspace.cert.receita_mensal;

-- COMMAND ----------

-- Tipo de cada objeto: VIEW, MATERIALIZED_VIEW, STREAMING_TABLE, MANAGED
SELECT table_name, table_type
FROM workspace.information_schema.tables
WHERE table_schema = 'cert'
  AND table_name IN ('v_receita_mensal', 'receita_mensal', 'orders_silver_sdp', 'receita_mensal_tbl');

-- COMMAND ----------

SELECT * FROM workspace.cert.v_receita_mensal ORDER BY mes;

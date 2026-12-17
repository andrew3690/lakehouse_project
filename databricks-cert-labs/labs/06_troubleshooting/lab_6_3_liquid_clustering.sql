-- Databricks notebook source
-- MAGIC %md
-- MAGIC # Lab 6.3 — Liquid Clustering e predictive optimization (1 h)

-- COMMAND ----------

CREATE OR REPLACE TABLE workspace.cert.orders_lc CLUSTER BY (o_custkey, o_orderdate)
AS SELECT * FROM workspace.cert.orders_silver;

-- COMMAND ----------

OPTIMIZE workspace.cert.orders_lc;

-- COMMAND ----------

DESCRIBE DETAIL workspace.cert.orders_lc;  -- veja clusteringColumns

-- COMMAND ----------

-- Troca as chaves sem reescrever os dados (vale para os próximos OPTIMIZE/escritas)
ALTER TABLE workspace.cert.orders_lc CLUSTER BY (o_orderdate);

-- COMMAND ----------

-- Deixa a predictive optimization escolher as chaves
ALTER TABLE workspace.cert.orders_lc CLUSTER BY AUTO;

-- COMMAND ----------

DESCRIBE HISTORY workspace.cert.orders_lc;

-- COMMAND ----------

-- Liquid Clustering não combina com particionamento nem com ZORDER: isto deve falhar
-- OPTIMIZE workspace.cert.orders_lc ZORDER BY (o_custkey);

-- COMMAND ----------

-- MAGIC %md
-- MAGIC ## Regras para fixar
-- MAGIC * Liquid Clustering **substitui** particionamento e Z-order e não pode ser combinado com eles.
-- MAGIC * `CLUSTER BY AUTO` só funciona em tabelas **gerenciadas** do Unity Catalog e depende de
-- MAGIC   **predictive optimization**.
-- MAGIC * Predictive optimization roda sozinha nas tabelas gerenciadas: `OPTIMIZE`, `VACUUM`, `ANALYZE`
-- MAGIC   e a escolha das chaves de clustering.

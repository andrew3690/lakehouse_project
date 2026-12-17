-- Databricks notebook source
-- MAGIC %md
-- MAGIC # Lab 2.1 — arquivo local e `read_files` (1 h)
-- MAGIC
-- MAGIC ## 1. Upload pela interface
-- MAGIC Baixe um CSV pequeno qualquer e suba por **New > Add or upload data > Create or modify table**.
-- MAGIC Escolha o schema `workspace.cert` e **revise os tipos sugeridos** antes de criar a tabela.
-- MAGIC
-- MAGIC ## 2. Ler o CSV de clientes do volume direto em SQL

-- COMMAND ----------

SELECT *
FROM read_files('/Volumes/workspace/cert/landing/customers', format => 'csv', header => true)
LIMIT 10;

-- COMMAND ----------

-- Veja os tipos que o read_files inferiu
DESCRIBE QUERY
SELECT * FROM read_files('/Volumes/workspace/cert/landing/customers', format => 'csv', header => true);

-- COMMAND ----------

-- MAGIC %md
-- MAGIC ## 3. Tabela bronze de clientes com CTAS

-- COMMAND ----------

CREATE OR REPLACE TABLE workspace.cert.customers_bronze AS
SELECT *
FROM read_files('/Volumes/workspace/cert/landing/customers', format => 'csv', header => true);

-- COMMAND ----------

SELECT count(*) AS clientes FROM workspace.cert.customers_bronze;  -- 150.000 no tpch sf1

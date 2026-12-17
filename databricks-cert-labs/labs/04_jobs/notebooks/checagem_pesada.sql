-- Databricks notebook source
-- MAGIC %md
-- MAGIC # checagem_pesada — Lab 4.2, passo 2
-- MAGIC
-- MAGIC Aponte a task `checagem` para este notebook **temporariamente**, com timeout de 30 s,
-- MAGIC para ver o status **Timed Out**. Depois volte para `checagem` e ajuste o limite.
-- MAGIC Não rode isto fora do job: o produto cartesiano consome a cota à toa.

-- COMMAND ----------

SELECT count(*)
FROM samples.tpch.lineitem a
CROSS JOIN samples.tpch.orders b
WHERE a.l_quantity + b.o_shippriority > 10;

-- Databricks notebook source
-- MAGIC %md
-- MAGIC # checagem — task SQL do job `cert_orders`
-- MAGIC Conta as linhas da silver do pipeline. Depende da task `pipeline`.

-- COMMAND ----------

SELECT count(*) AS linhas_silver,
       count_if(o_totalprice IS NULL) AS precos_nulos
FROM workspace.cert.orders_silver_sdp;

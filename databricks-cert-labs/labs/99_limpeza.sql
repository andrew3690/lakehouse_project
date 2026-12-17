-- Databricks notebook source
-- MAGIC %md
-- MAGIC # 99 — limpeza (rode só depois da prova, ou para recomeçar do zero)
-- MAGIC
-- MAGIC Antes, pela interface: apague os jobs `cert_orders` e `cert_relatorio`, o pipeline
-- MAGIC `cert_orders_sdp` e rode `databricks bundle destroy -t dev` / `-t prod`.
-- MAGIC As linhas destrutivas estão comentadas de propósito.

-- COMMAND ----------

DROP SCHEMA IF EXISTS workspace.cert_dev CASCADE;

-- COMMAND ----------

DROP SCHEMA IF EXISTS workspace.cert_teste CASCADE;

-- COMMAND ----------

-- Apaga TUDO do projeto, inclusive o volume com os lotes:
-- DROP SCHEMA IF EXISTS workspace.cert CASCADE;

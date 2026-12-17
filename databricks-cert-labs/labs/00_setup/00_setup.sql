-- Databricks notebook source
-- MAGIC %md
-- MAGIC # Lab 0 — preparar o projeto (30 min)
-- MAGIC
-- MAGIC 1. Rode este notebook em **serverless** (Free Edition).
-- MAGIC 2. Depois abra `00_gerador` e rode uma vez (ele grava o lote 1 e o CSV de clientes).
-- MAGIC
-- MAGIC Tudo no projeto vive em `workspace.cert` e o pouso dos arquivos fica no volume `workspace.cert.landing`.

-- COMMAND ----------

CREATE SCHEMA IF NOT EXISTS workspace.cert;

-- COMMAND ----------

CREATE VOLUME IF NOT EXISTS workspace.cert.landing;

-- COMMAND ----------

-- MAGIC %md
-- MAGIC Confira no **Catalog Explorer**: `workspace` > `cert` > Volumes > `landing`.

-- COMMAND ----------

SHOW VOLUMES IN workspace.cert;

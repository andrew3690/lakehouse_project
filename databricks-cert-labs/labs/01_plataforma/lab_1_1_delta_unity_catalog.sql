-- Databricks notebook source
-- MAGIC %md
-- MAGIC # Lab 1.1 — Delta e Unity Catalog na prática (1 h)
-- MAGIC
-- MAGIC Versões esperadas da tabela: **0** = CREATE, **1** = UPDATE, **2** = DELETE, **3** = RESTORE.

-- COMMAND ----------

-- 1. Tabela a partir de samples.tpch.nation
CREATE OR REPLACE TABLE workspace.cert.nation AS
SELECT * FROM samples.tpch.nation;

-- COMMAND ----------

UPDATE workspace.cert.nation
SET n_comment = 'atualizado no lab 1.1'
WHERE n_nationkey IN (0, 1, 2);

-- COMMAND ----------

DELETE FROM workspace.cert.nation
WHERE n_regionkey = 4;

-- COMMAND ----------

SELECT count(*) AS linhas_atuais FROM workspace.cert.nation;  -- 25 - 5 = 20

-- COMMAND ----------

-- 2. Histórico: versão, operação e operationMetrics de cada commit
DESCRIBE HISTORY workspace.cert.nation;

-- COMMAND ----------

SELECT version, timestamp, operation, operationMetrics
FROM (DESCRIBE HISTORY workspace.cert.nation)
ORDER BY version;

-- COMMAND ----------

-- 3. Time travel: lê a versão antiga SEM mudar a tabela
SELECT count(*) AS linhas_v1 FROM workspace.cert.nation VERSION AS OF 1;

-- COMMAND ----------

-- RESTORE: cria um commit novo que devolve a tabela ao estado da versão 1
RESTORE TABLE workspace.cert.nation TO VERSION AS OF 1;

-- COMMAND ----------

SELECT count(*) AS linhas_depois_restore FROM workspace.cert.nation;  -- volta a 25

-- COMMAND ----------

DESCRIBE HISTORY workspace.cert.nation;  -- repare: o RESTORE virou a versão 3, nada foi apagado do histórico

-- COMMAND ----------

-- 4. Formato, localização gerenciada e número de arquivos
SELECT format, location, numFiles, sizeInBytes, properties
FROM (DESCRIBE DETAIL workspace.cert.nation);

-- COMMAND ----------

-- MAGIC %md
-- MAGIC ## 5. Catalog Explorer
-- MAGIC Navegue: **Catalog** > `workspace` > `cert` > tabela `nation` (abas *Overview*, *History*, *Lineage*)
-- MAGIC e o volume `landing`. Na aba **Lineage** você verá `samples.tpch.nation` como origem.
-- MAGIC
-- MAGIC ## Perguntas para fixar
-- MAGIC * O que é o transaction log (`_delta_log`)?
-- MAGIC * Qual a diferença entre time travel e `RESTORE`?
-- MAGIC * Por que o namespace tem três níveis?
-- MAGIC
-- MAGIC Respostas em `docs/respostas_perguntas.md`.

-- Databricks notebook source
-- MAGIC %md
-- MAGIC # Lab 7.1 — tabelas gerenciadas e externas (1 h, parte conceitual)
-- MAGIC
-- MAGIC No Free Edition não dá para criar external location (não há storage próprio).
-- MAGIC Pratique o lado gerenciado e estude o externo.

-- COMMAND ----------

-- 1. Confira "Type: MANAGED" e a localização
DESCRIBE EXTENDED workspace.cert.orders_silver;

-- COMMAND ----------

-- 2. DROP e UNDROP numa cópia gerenciada (prazo de 7 dias)
CREATE OR REPLACE TABLE workspace.cert.orders_silver_copia AS
SELECT * FROM workspace.cert.orders_silver;

-- COMMAND ----------

DROP TABLE workspace.cert.orders_silver_copia;

-- COMMAND ----------

SHOW TABLES DROPPED IN workspace.cert;

-- COMMAND ----------

UNDROP TABLE workspace.cert.orders_silver_copia;
-- Se houver mais de uma tabela dropada com o mesmo nome: UNDROP TABLE WITH ID '<table_id>';

-- COMMAND ----------

SELECT count(*) FROM workspace.cert.orders_silver_copia;

-- COMMAND ----------

-- MAGIC %md
-- MAGIC ## 3. Ciclo da tabela externa (só estude)
-- MAGIC ```sql
-- MAGIC -- exige uma EXTERNAL LOCATION cobrindo o caminho (e uma STORAGE CREDENTIAL por trás dela)
-- MAGIC CREATE TABLE workspace.cert.orders_ext
-- MAGIC LOCATION 's3://meu-bucket/cert/orders_ext'
-- MAGIC AS SELECT * FROM workspace.cert.orders_silver;
-- MAGIC
-- MAGIC DROP TABLE workspace.cert.orders_ext;  -- só os metadados somem; os arquivos ficam no bucket
-- MAGIC ```
-- MAGIC
-- MAGIC ## 4. Conversão externa → gerenciada
-- MAGIC ```sql
-- MAGIC ALTER TABLE workspace.cert.orders_ext SET MANAGED;    -- vira gerenciada sem perder o histórico
-- MAGIC ALTER TABLE workspace.cert.orders_ext UNSET MANAGED;  -- desfaz a conversão (em até 14 dias)
-- MAGIC ```
-- MAGIC Questão de exemplo do guia: desfazer a conversão para gerenciada → **`ALTER TABLE ... UNSET MANAGED`**.

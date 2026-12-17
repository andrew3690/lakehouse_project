-- Databricks notebook source
-- MAGIC %md
-- MAGIC # Lab 7.3 — máscara de coluna e filtro de linha por grupo (1,5 h)
-- MAGIC
-- MAGIC Questão de exemplo do guia: mascarar coluna por grupo → função de máscara com
-- MAGIC **`is_account_group_member`**.

-- COMMAND ----------

CREATE OR REPLACE FUNCTION workspace.cert.mask_preco(p DECIMAL(18,2))
RETURNS DECIMAL(18,2)
RETURN CASE WHEN is_account_group_member('financeiro') THEN p ELSE NULL END;

-- COMMAND ----------

ALTER TABLE workspace.cert.orders_silver
  ALTER COLUMN o_totalprice SET MASK workspace.cert.mask_preco;

-- COMMAND ----------

CREATE OR REPLACE FUNCTION workspace.cert.filtro_urgente(prio STRING)
RETURNS BOOLEAN
RETURN is_account_group_member('gestores') OR prio <> '1-URGENT';

-- COMMAND ----------

ALTER TABLE workspace.cert.orders_silver
  SET ROW FILTER workspace.cert.filtro_urgente ON (o_orderpriority);

-- COMMAND ----------

-- 1. Você não está nos grupos: preço vem nulo e os pedidos urgentes somem
SELECT o_orderpriority,
       count(*)                       AS pedidos,
       count_if(o_totalprice IS NULL) AS precos_mascarados
FROM workspace.cert.orders_silver
GROUP BY ALL
ORDER BY o_orderpriority;

-- COMMAND ----------

-- MAGIC %md
-- MAGIC ## 2. Sem grupos? Troque a condição por `current_user()` para ver o efeito
-- MAGIC Descomente, troque o e-mail e rode. Como a função é a mesma (`CREATE OR REPLACE`),
-- MAGIC a máscara já aplicada na coluna passa a usar a regra nova.

-- COMMAND ----------

-- CREATE OR REPLACE FUNCTION workspace.cert.mask_preco(p DECIMAL(18,2))
-- RETURNS DECIMAL(18,2)
-- RETURN CASE WHEN current_user() = 'seu-email@exemplo.com' THEN p ELSE NULL END;

-- COMMAND ----------

-- MAGIC %md
-- MAGIC ## 3. Remover a máscara e o filtro (necessário antes do Lab 7.4)

-- COMMAND ----------

ALTER TABLE workspace.cert.orders_silver ALTER COLUMN o_totalprice DROP MASK;

-- COMMAND ----------

ALTER TABLE workspace.cert.orders_silver DROP ROW FILTER;

-- COMMAND ----------

SELECT count(*) AS pedidos, count_if(o_totalprice IS NULL) AS precos_nulos
FROM workspace.cert.orders_silver;

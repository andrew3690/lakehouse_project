-- Databricks notebook source
-- MAGIC %md
-- MAGIC # Lab 7.4 — políticas ABAC (1,5 h, parte conceitual)
-- MAGIC
-- MAGIC ABAC aplica filtro e máscara pelas **tags** das colunas, sem mexer tabela por tabela.
-- MAGIC Tente no Free Edition. Se tags governadas ou ABAC não estiverem liberados, estude a sintaxe.
-- MAGIC
-- MAGIC Pré-requisitos: máscara do Lab 7.3 removida; para a política funcionar, a tag `sensivel`
-- MAGIC precisa ser uma **governed tag** (Catalog > Governed tags) e o grupo `financeiro` precisa existir.

-- COMMAND ----------

ALTER TABLE workspace.cert.orders_silver
  ALTER COLUMN o_totalprice SET TAGS ('sensivel' = 'financeiro');

-- COMMAND ----------

CREATE POLICY mascara_financeiro
ON SCHEMA workspace.cert
COLUMN MASK workspace.cert.mask_preco
TO `account users` EXCEPT `financeiro`
FOR TABLES
MATCH COLUMNS has_tag_value('sensivel', 'financeiro') AS col
ON COLUMN col;

-- COMMAND ----------

SELECT count(*) AS pedidos, count_if(o_totalprice IS NULL) AS precos_mascarados
FROM workspace.cert.orders_silver;

-- COMMAND ----------

-- Limpeza
DROP POLICY mascara_financeiro ON SCHEMA workspace.cert;

-- COMMAND ----------

ALTER TABLE workspace.cert.orders_silver
  ALTER COLUMN o_totalprice UNSET TAGS ('sensivel');

-- COMMAND ----------

-- MAGIC %md
-- MAGIC | Recurso | Escopo | Quando usar |
-- MAGIC |---|---|---|
-- MAGIC | `SET MASK` e `SET ROW FILTER` na tabela | Uma tabela | Poucos casos pontuais |
-- MAGIC | Política ABAC (`CREATE POLICY`) | Catálogo, schema ou tabela, por tag | Regra central que vale para tabelas atuais e futuras |
-- MAGIC | Política ABAC DENY | Metastore, catálogo ou schema | Bloquear um privilégio acima de qualquer GRANT |
-- MAGIC
-- MAGIC **Perguntas para fixar:** o que acontece com os arquivos no `DROP` de uma tabela gerenciada e de
-- MAGIC uma externa? Por que a Databricks recomenda ligar a política ABAC no nível mais alto possível?

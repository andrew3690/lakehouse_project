# Databricks notebook source
# MAGIC %md
# MAGIC # Lab 2.4 — JSON aninhado (1,5 h)

# COMMAND ----------

from pyspark.sql import functions as F

items = (spark.table("workspace.cert.orders_bronze")
         .select("o_orderkey", F.explode("items").alias("item"))
         .select("o_orderkey", "item.*"))
items.write.mode("overwrite").saveAsTable("workspace.cert.order_items_bronze")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Confira que cada pedido virou várias linhas

# COMMAND ----------

display(spark.sql("""
  SELECT (SELECT count(DISTINCT o_orderkey) FROM workspace.cert.orders_bronze)      AS pedidos,
         (SELECT count(*)                   FROM workspace.cert.order_items_bronze) AS linhas_de_item
"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. O mesmo em SQL: `LATERAL VIEW explode` e `explode()` no SELECT

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT o_orderkey, item.*
# MAGIC FROM workspace.cert.orders_bronze
# MAGIC LATERAL VIEW explode(items) t AS item
# MAGIC LIMIT 20;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT o_orderkey, explode(items) AS item
# MAGIC FROM workspace.cert.orders_bronze
# MAGIC LIMIT 20;

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. JSON como texto: `schema_of_json`, `from_json` e acesso por caminho (`raw:campo`)

# COMMAND ----------

raw = (spark.read.text("/Volumes/workspace/cert/landing/orders")
       .withColumnRenamed("value", "raw"))
raw.createOrReplaceTempView("orders_raw")

# schema_of_json precisa de um literal: pegamos uma linha de exemplo
amostra = raw.first()["raw"]
ddl = spark.range(1).select(F.schema_of_json(F.lit(amostra)).alias("s")).first()["s"]
print(ddl)

# COMMAND ----------

parsed = raw.select(F.from_json("raw", ddl).alias("j")).select("j.*")
display(parsed.limit(10))

# COMMAND ----------

# MAGIC %sql
# MAGIC -- from_json em SQL com schema DDL explícito
# MAGIC SELECT j.o_orderkey, j.o_totalprice, size(j.items) AS qtd_itens
# MAGIC FROM (
# MAGIC   SELECT from_json(raw, 'o_orderkey BIGINT, o_totalprice DOUBLE,
# MAGIC                          items ARRAY<STRUCT<l_linenumber: INT, l_partkey: BIGINT>>') AS j
# MAGIC   FROM orders_raw
# MAGIC )
# MAGIC LIMIT 10;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Acesso por caminho em uma coluna STRING com JSON
# MAGIC SELECT raw:o_orderkey                         AS chave,
# MAGIC        raw:o_totalprice::decimal(18,2)        AS preco,
# MAGIC        raw:items[0].l_partkey                 AS primeira_peca,
# MAGIC        raw:items[*].l_quantity                AS todas_as_qtds
# MAGIC FROM orders_raw
# MAGIC LIMIT 10;

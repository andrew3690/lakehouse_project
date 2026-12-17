# Databricks notebook source
# MAGIC %md
# MAGIC # Lab 3.1 — bronze para silver (2 h)
# MAGIC
# MAGIC Faça em Python e em SQL: a prova mostra SQL sempre que possível.

# COMMAND ----------

from pyspark.sql import functions as F, Window

bronze = spark.table("workspace.cert.orders_bronze")
bronze.printSchema()

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Tipos e nulos
# MAGIC No JSON, `o_orderdate` chega como string e `o_totalprice` como double.

# COMMAND ----------

typed = (bronze
         .withColumn("o_orderdate", F.to_date("o_orderdate"))
         .withColumn("o_totalprice", F.col("o_totalprice").cast("decimal(18,2)")))

sem_nulos = typed.dropna(subset=["o_totalprice"])                       # forma 1: remove
preenchido = typed.withColumn("o_totalprice",                           # forma 2: preenche
                              F.coalesce("o_totalprice", F.lit(0).cast("decimal(18,2)")))

print("bronze:", typed.count(),
      "| dropna:", sem_nulos.count(),
      "| coalesce (nulos que viraram 0):", preenchido.where("o_totalprice = 0").count())

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Duplicatas de duas formas

# COMMAND ----------

v1 = typed.dropDuplicates(["o_orderkey"])
w = Window.partitionBy("o_orderkey").orderBy(F.col("o_totalprice").desc_nulls_last())
v2 = typed.withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn")

print("v1 dropDuplicates:", v1.count(), "| preços nulos que sobraram:", v1.where("o_totalprice IS NULL").count())
print("v2 row_number    :", v2.count(), "| preços nulos que sobraram:", v2.where("o_totalprice IS NULL").count())
# Mesmo número de linhas, mas dropDuplicates escolhe uma linha qualquer: pode ficar com a versão de preço nulo.
# A janela ordenada escolhe a linha "boa" de forma determinística.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Grave a silver (Python) e faça o mesmo em SQL com `QUALIFY`

# COMMAND ----------

SILVER_COLS = ["o_orderkey", "o_custkey", "o_orderstatus", "o_totalprice", "o_orderdate",
               "o_orderpriority", "o_clerk", "o_shippriority", "o_comment", "o_channel"]

(v2.select(*[c for c in SILVER_COLS if c in v2.columns])
   .write.mode("overwrite").option("overwriteSchema", "true")
   .saveAsTable("workspace.cert.orders_silver"))

display(spark.sql("DESCRIBE workspace.cert.orders_silver"))

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE workspace.cert.orders_silver_sql AS
# MAGIC SELECT o_orderkey, o_custkey, o_orderstatus,
# MAGIC        CAST(o_totalprice AS DECIMAL(18,2)) AS o_totalprice,
# MAGIC        TO_DATE(o_orderdate)                AS o_orderdate,
# MAGIC        o_orderpriority, o_clerk, o_shippriority, o_comment, o_channel
# MAGIC FROM workspace.cert.orders_bronze
# MAGIC QUALIFY ROW_NUMBER() OVER (PARTITION BY o_orderkey
# MAGIC                            ORDER BY o_totalprice DESC NULLS LAST) = 1;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT (SELECT count(*) FROM workspace.cert.orders_silver)     AS silver_python,
# MAGIC        (SELECT count(*) FROM workspace.cert.orders_silver_sql) AS silver_sql;

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. `MERGE INTO` com um lote novo
# MAGIC O lote tem 5 pedidos que já existem (preço +10%, devem ser **atualizados**) e pedidos novos
# MAGIC tirados de `samples.tpch.orders` (devem ser **inseridos**). Ele fica numa temp view, para não
# MAGIC mexer no volume de pouso que os outros labs usam.

# COMMAND ----------

base_cols = ["o_orderkey", "o_custkey", "o_orderstatus", "o_totalprice", "o_orderdate",
             "o_orderpriority", "o_clerk", "o_shippriority", "o_comment"]

alterados = (spark.table("workspace.cert.orders_silver").select(*base_cols).limit(5)
             .withColumn("o_totalprice", (F.col("o_totalprice") * 1.1).cast("decimal(18,2)")))
novos = (spark.table("samples.tpch.orders").sample(fraction=0.0002, seed=99)
         .join(spark.table("workspace.cert.orders_silver").select("o_orderkey"), "o_orderkey", "left_anti")
         .select(*base_cols))

alterados.unionByName(novos).createOrReplaceTempView("lote_novo")
print("atualizações esperadas:", alterados.count(), "| inserções esperadas:", novos.count())

# COMMAND ----------

# MAGIC %sql
# MAGIC MERGE INTO workspace.cert.orders_silver AS t
# MAGIC USING lote_novo AS s
# MAGIC ON t.o_orderkey = s.o_orderkey
# MAGIC WHEN MATCHED THEN UPDATE SET
# MAGIC   t.o_totalprice  = s.o_totalprice,
# MAGIC   t.o_orderstatus = s.o_orderstatus
# MAGIC WHEN NOT MATCHED THEN INSERT
# MAGIC   (o_orderkey, o_custkey, o_orderstatus, o_totalprice, o_orderdate,
# MAGIC    o_orderpriority, o_clerk, o_shippriority, o_comment)
# MAGIC VALUES
# MAGIC   (s.o_orderkey, s.o_custkey, s.o_orderstatus, s.o_totalprice, s.o_orderdate,
# MAGIC    s.o_orderpriority, s.o_clerk, s.o_shippriority, s.o_comment);

# COMMAND ----------

# MAGIC %sql
# MAGIC -- num_updated_rows / num_inserted_rows do último commit
# MAGIC SELECT version, operation, operationMetrics
# MAGIC FROM (DESCRIBE HISTORY workspace.cert.orders_silver)
# MAGIC ORDER BY version DESC LIMIT 1;

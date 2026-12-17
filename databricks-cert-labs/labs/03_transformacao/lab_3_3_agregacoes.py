# Databricks notebook source
# MAGIC %md
# MAGIC # Lab 3.3 — agregações e estatísticas (1 h)

# COMMAND ----------

import time
from pyspark.sql import functions as F

orders = spark.table("samples.tpch.orders")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Por cliente e mês: soma, média e contagem

# COMMAND ----------

por_cliente_mes = (orders
                   .groupBy("o_custkey", F.date_trunc("month", "o_orderdate").alias("mes"))
                   .agg(F.sum("o_totalprice").alias("total"),
                        F.avg("o_totalprice").alias("ticket_medio"),
                        F.count("*").alias("pedidos")))
display(por_cliente_mes.orderBy(F.desc("total")).limit(20))

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT o_custkey, date_trunc('month', o_orderdate) AS mes,
# MAGIC        SUM(o_totalprice) AS total, AVG(o_totalprice) AS ticket_medio, COUNT(*) AS pedidos
# MAGIC FROM samples.tpch.orders
# MAGIC GROUP BY ALL
# MAGIC ORDER BY total DESC
# MAGIC LIMIT 20;

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. `countDistinct` vs `approx_count_distinct` em `lineitem`: tempo e erro

# COMMAND ----------

li = spark.table("samples.tpch.lineitem")

t = time.time()
exato = li.select(F.countDistinct("l_orderkey")).first()[0]
t_exato = time.time() - t

t = time.time()
aprox = li.select(F.approx_count_distinct("l_orderkey", rsd=0.05)).first()[0]
t_aprox = time.time() - t

print(f"exato={exato:,} em {t_exato:.1f}s | aprox={aprox:,} em {t_aprox:.1f}s "
      f"| erro={abs(aprox - exato) / exato:.2%}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. `describe()`, `summary()` e `pivot` por prioridade

# COMMAND ----------

display(orders.select("o_totalprice", "o_shippriority").describe())

# COMMAND ----------

display(orders.select("o_totalprice").summary("count", "min", "25%", "50%", "75%", "max"))

# COMMAND ----------

pivot = (orders
         .groupBy(F.year("o_orderdate").alias("ano"))
         .pivot("o_orderpriority")
         .agg(F.count("*"))
         .orderBy("ano"))
display(pivot)

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM (
# MAGIC   SELECT year(o_orderdate) AS ano, o_orderpriority FROM samples.tpch.orders
# MAGIC )
# MAGIC PIVOT (count(*) FOR o_orderpriority IN
# MAGIC        ('1-URGENT', '2-HIGH', '3-MEDIUM', '4-NOT SPECIFIED', '5-LOW'))
# MAGIC ORDER BY ano;

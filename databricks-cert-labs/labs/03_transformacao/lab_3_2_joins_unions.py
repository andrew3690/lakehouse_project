# Databricks notebook source
# MAGIC %md
# MAGIC # Lab 3.2 — joins e unions (1,5 h)

# COMMAND ----------

from pyspark.sql import functions as F

orders = spark.table("workspace.cert.orders_silver")
customers = spark.table("workspace.cert.customers_bronze")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Inner vs left join: quantos pedidos ficam sem cliente?

# COMMAND ----------

inner = orders.join(customers, orders.o_custkey == customers.c_custkey, "inner")
left = orders.join(customers, orders.o_custkey == customers.c_custkey, "left")

print("pedidos:", orders.count(), "| inner:", inner.count(), "| left:", left.count(),
      "| sem cliente:", left.where("c_custkey IS NULL").count())

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT count(*) AS pedidos_sem_cliente
# MAGIC FROM workspace.cert.orders_silver o
# MAGIC LEFT JOIN workspace.cert.customers_bronze c ON o.o_custkey = c.c_custkey
# MAGIC WHERE c.c_custkey IS NULL;

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Broadcast de `nation`: procure `BroadcastHashJoin` no plano

# COMMAND ----------

nation = spark.table("samples.tpch.nation")
com_pais = customers.join(F.broadcast(nation), customers.c_nationkey == nation.n_nationkey)
com_pais.explain()

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Em SQL, o mesmo com hint
# MAGIC EXPLAIN
# MAGIC SELECT /*+ BROADCAST(n) */ c.c_name, n.n_name
# MAGIC FROM workspace.cert.customers_bronze c
# MAGIC JOIN samples.tpch.nation n ON c.c_nationkey = n.n_nationkey;

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Join encadeado (customer → nation → region) e `crossJoin` pequeno

# COMMAND ----------

region = spark.table("samples.tpch.region")
cli_regiao = (spark.table("samples.tpch.customer")
              .join(nation, F.col("c_nationkey") == F.col("n_nationkey"))
              .join(region, F.col("n_regionkey") == F.col("r_regionkey"))
              .groupBy("r_name", "n_name").count()
              .orderBy("r_name", "n_name"))
display(cli_regiao)

# COMMAND ----------

meses = spark.range(1, 13).withColumnRenamed("id", "mes")
grade = region.select("r_name").crossJoin(meses)
print("regiões x meses =", grade.count())  # 5 x 12 = 60
display(grade.orderBy("r_name", "mes"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. `union` vs `unionByName(..., allowMissingColumns=True)`

# COMMAND ----------

bronze = spark.table("workspace.cert.orders_bronze").drop("items", "_rescued_data")
lote_sem_canal = bronze.where("o_channel IS NULL").drop("o_channel")
lote_com_canal = bronze.where("o_channel IS NOT NULL")

try:
    lote_sem_canal.union(lote_com_canal).count()
except Exception as e:
    print("union por posição falhou (número de colunas diferente):\n", str(e)[:400])

unido = lote_sem_canal.unionByName(lote_com_canal, allowMissingColumns=True)
display(unido.groupBy("o_channel").count())

# COMMAND ----------

# Pior que falhar: union por posição com a mesma quantidade de colunas mistura dados em silêncio
a = bronze.select("o_orderkey", "o_custkey")
b = bronze.select("o_custkey", "o_orderkey")
display(a.limit(3).union(b.limit(3)))        # nas 3 últimas linhas, "o_orderkey" contém o o_custkey
display(a.limit(3).unionByName(b.limit(3)))  # alinhado pelo nome: correto

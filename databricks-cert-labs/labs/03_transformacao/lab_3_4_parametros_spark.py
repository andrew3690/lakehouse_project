# Databricks notebook source
# MAGIC %md
# MAGIC # Lab 3.4 — parâmetros do Spark (1,5 h, parte conceitual)
# MAGIC
# MAGIC No serverless, entre os parâmetros de ajuste, só `spark.sql.shuffle.partitions` pode ser alterado.
# MAGIC Rode a mesma agregação com `8`, `200` e `auto` e compare o tempo e o número de tasks
# MAGIC (link **See performance** embaixo da célula → query profile).

# COMMAND ----------

import time
from pyspark.sql import functions as F


def medir(valor):
    spark.conf.set("spark.sql.shuffle.partitions", valor)
    t = time.time()
    (spark.table("samples.tpch.lineitem")
     .groupBy("l_suppkey")
     .agg(F.sum("l_extendedprice").alias("receita"), F.count("*").alias("linhas"))
     .collect())
    return time.time() - t


resultados = {v: medir(v) for v in ["8", "200", "auto"]}
for v, s in resultados.items():
    print(f"shuffle.partitions={v:>4}: {s:.1f}s")

# COMMAND ----------

# MAGIC %md
# MAGIC Obs.: o AQE junta partições pequenas depois do shuffle, então o número de tasks no profile
# MAGIC pode ser menor que o valor configurado. Rode cada valor mais de uma vez: a primeira execução
# MAGIC paga o aquecimento.

# COMMAND ----------

# Broadcast no serverless: use o hint, já que autoBroadcastJoinThreshold não é configurável lá
nation = spark.table("samples.tpch.nation")
spark.table("samples.tpch.customer").join(F.broadcast(nation),
                                          F.col("c_nationkey") == F.col("n_nationkey")).explain()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Tabela para estudar (cluster clássico)
# MAGIC
# MAGIC | Parâmetro | O que controla | Quando mexer |
# MAGIC |---|---|---|
# MAGIC | `spark.sql.shuffle.partitions` | Partições depois de um shuffle (join, groupBy) | Poucas partições grandes ou muitas pequenas demais |
# MAGIC | `spark.default.parallelism` | Paralelismo padrão das operações de RDD | Raramente em DataFrame; vale para RDD |
# MAGIC | `spark.executor.memory` | Memória de cada executor | Spill frequente ou OOM nos executores |
# MAGIC | `spark.driver.memory` | Memória do driver | `collect()` grande ou broadcast muito grande |
# MAGIC | `spark.sql.autoBroadcastJoinThreshold` | Tamanho máximo de tabela para broadcast automático | Tabela pequena que não está sendo broadcast; `-1` desliga |
# MAGIC
# MAGIC A prova pede para ajustar e medir de novo: registre sempre o tempo antes e depois.

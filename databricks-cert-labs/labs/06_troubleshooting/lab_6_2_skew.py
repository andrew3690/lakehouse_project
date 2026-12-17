# Databricks notebook source
# MAGIC %md
# MAGIC # Lab 6.2 — skew, shuffle e spill (1,5 h)
# MAGIC
# MAGIC No serverless não existe Spark UI: o equivalente é o **query profile**, pelo link
# MAGIC **See performance** embaixo de cada célula. Questão de exemplo do guia: skew num `groupBy`
# MAGIC → **salting da chave**.

# COMMAND ----------

from pyspark.sql import functions as F

# 90% das linhas caem na chave 1
df = spark.range(5_000_000).withColumn(
    "chave", F.when(F.rand() < 0.9, F.lit(1)).otherwise((F.rand() * 1000).cast("int")))

# COMMAND ----------

# Versão ingênua: uma partição recebe quase tudo
df.groupBy("chave").count().collect()

# COMMAND ----------

# Salting: espalha a chave quente em 16 partes e agrega em duas etapas
salted = df.withColumn("sal", (F.rand() * 16).cast("int"))
(salted.groupBy("chave", "sal").count()
       .groupBy("chave").agg(F.sum("count").alias("count")).collect())

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Compare os dois query profiles
# MAGIC Tempo total, linhas por operador e o tempo máximo de task vs mediana.
# MAGIC
# MAGIC ## 2. O que cada sintoma significa no Spark UI clássico
# MAGIC
# MAGIC | Sintoma no Spark UI | Problema | Correção típica |
# MAGIC |---|---|---|
# MAGIC | Duração máxima da task muito acima da mediana | Skew | Salting, AQE skew join, broadcast do lado pequeno |
# MAGIC | Shuffle read/write muito grande | Shuffle excessivo | Filtrar e projetar antes, broadcast join, menos `groupBy` encadeados |
# MAGIC | Spill (memory) e spill (disk) maiores que zero | Memória insuficiente por partição | Mais partições de shuffle, mais memória no executor |

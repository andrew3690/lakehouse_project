# Databricks notebook source
# MAGIC %md
# MAGIC # sem_dados — ramo *false* do If/else (Lab 4.2)
# MAGIC Só registra que o lote veio vazio.

# COMMAND ----------

from pyspark.sql import functions as F

(spark.createDataFrame([("sem dados",)], "mensagem string")
 .withColumn("registrado_em", F.current_timestamp())
 .write.mode("append").saveAsTable("workspace.cert.log_execucoes"))
print("sem dados")

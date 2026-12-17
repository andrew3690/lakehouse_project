# Databricks notebook source
# MAGIC %md
# MAGIC # alerta — task com Run if = **At least one failed** (Lab 4.2, passo 5)
# MAGIC Só roda quando alguma task anterior falha. Num caso real, mandaria e-mail/Slack;
# MAGIC aqui registra numa tabela. (Notificações nativas do job também resolvem isso.)

# COMMAND ----------

dbutils.widgets.text("job_run_id", "")
from pyspark.sql import functions as F

(spark.createDataFrame([("ALERTA: task falhou", dbutils.widgets.get("job_run_id"))],
                       "mensagem string, job_run_id string")
 .withColumn("registrado_em", F.current_timestamp())
 .write.mode("append").option("mergeSchema", "true")
 .saveAsTable("workspace.cert.log_execucoes"))
print("alerta registrado")

# Databricks notebook source
# MAGIC %md
# MAGIC # 01_bronze — task `bronze` do bundle `cert_orders` (Lab 5.2)
# MAGIC
# MAGIC Auto Loader do Lab 2.3, parametrizado. Publica a contagem de linhas novas em
# MAGIC `dbutils.jobs.taskValues` (chave `linhas`) para a task *If/else condition* do Lab 4.2.
# MAGIC
# MAGIC * `catalog` / `schema`: destino da tabela (o bundle do Lab 5.2 manda `cert_dev`).
# MAGIC * `forcar_falha=true`: provoca erro para ver os retries do Lab 4.2.

# COMMAND ----------

dbutils.widgets.text("catalog", "workspace")
dbutils.widgets.text("schema", "cert")
dbutils.widgets.text("landing", "/Volumes/workspace/cert/landing/orders")
dbutils.widgets.dropdown("forcar_falha", "false", ["false", "true"])

catalog = dbutils.widgets.get("catalog")
schema = dbutils.widgets.get("schema")
landing = dbutils.widgets.get("landing")

if dbutils.widgets.get("forcar_falha") == "true":
    raise RuntimeError("Falha forçada para testar retries (Lab 4.2)")

table = f"{catalog}.{schema}.orders_bronze"
# Mesmo checkpoint do Lab 2.3 quando o destino é workspace.cert, para continuar de onde parou.
chk = ("/Volumes/workspace/cert/landing/_chk/orders_bronze"
       if (catalog, schema) == ("workspace", "cert")
       else f"/Volumes/workspace/cert/landing/_chk/orders_bronze_{catalog}_{schema}")

spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog}.{schema}")

# COMMAND ----------

q = (spark.readStream.format("cloudFiles")
     .option("cloudFiles.format", "json")
     .option("cloudFiles.schemaLocation", chk)
     .option("cloudFiles.inferColumnTypes", "true")
     .load(landing)
     .writeStream
     .option("checkpointLocation", chk)
     .option("mergeSchema", "true")
     .trigger(availableNow=True)
     .toTable(table))
q.awaitTermination()

n = sum(p["numInputRows"] if isinstance(p, dict) else p.numInputRows for p in q.recentProgress)
print(f"{table}: {n} linhas novas")

# COMMAND ----------

dbutils.jobs.taskValues.set(key="linhas", value=n)

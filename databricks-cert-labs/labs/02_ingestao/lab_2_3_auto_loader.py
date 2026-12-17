# Databricks notebook source
# MAGIC %md
# MAGIC # Lab 2.3 — Auto Loader e evolução de schema (2,5 h)
# MAGIC
# MAGIC No serverless só os gatilhos `availableNow` e `once` funcionam: o stream processa o que existe e para.
# MAGIC
# MAGIC **Duas diferenças em relação ao PDF, de propósito:**
# MAGIC 1. O `writeStream` leva `.option("mergeSchema", "true")`. Sem isso, depois que o Auto Loader
# MAGIC    adiciona `o_channel`, a escrita na tabela Delta falha por schema diferente do destino.
# MAGIC 2. O stream em modo `rescue` é iniciado **antes** do lote 3. Se ele começasse depois, a inferência
# MAGIC    inicial já veria `o_channel` e nada iria para `_rescued_data`.

# COMMAND ----------

# MAGIC %run ../00_setup/gerador_lib

# COMMAND ----------

SRC = "/Volumes/workspace/cert/landing/orders"
CHK = "/Volumes/workspace/cert/landing/_chk/orders_bronze"
CHK_RESCUE = "/Volumes/workspace/cert/landing/_chk/orders_bronze_rescue"


def run_bronze(table, chk, evolution_mode=None):
    reader = (spark.readStream.format("cloudFiles")
              .option("cloudFiles.format", "json")
              .option("cloudFiles.schemaLocation", chk)
              .option("cloudFiles.inferColumnTypes", "true"))
    if evolution_mode:
        reader = reader.option("cloudFiles.schemaEvolutionMode", evolution_mode)
    q = (reader.load(SRC)
         .writeStream
         .option("checkpointLocation", chk)
         .option("mergeSchema", "true")
         .trigger(availableNow=True)
         .toTable(table))
    q.awaitTermination()
    # recentProgress pode vir como dict ou como objeto, dependendo da versão do runtime
    linhas = sum(p["numInputRows"] if isinstance(p, dict) else p.numInputRows
                 for p in q.recentProgress)
    print(f"{table}: {linhas} linhas novas nesta execução")
    return linhas

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Primeira execução (modo padrão `addNewColumns`) e contagem

# COMMAND ----------

run_bronze("workspace.cert.orders_bronze", CHK)
display(spark.sql("SELECT count(*) AS linhas FROM workspace.cert.orders_bronze"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4 (preparo). Stream em modo `rescue`, em outra tabela e outro checkpoint — antes do lote 3

# COMMAND ----------

run_bronze("workspace.cert.orders_bronze_rescue", CHK_RESCUE, evolution_mode="rescue")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Lote 3 com a coluna nova `o_channel` (rode **uma vez só**)

# COMMAND ----------

drop_batch(3, extra_col=True)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Rode o stream de novo: no `addNewColumns` ele falha uma vez, atualiza o schema e passa na seguinte
# MAGIC Anote a mensagem de erro (algo como `UNKNOWN_FIELD_EXCEPTION.NEW_FIELDS_IN_RECORD_WITH_FILE_PATH`).

# COMMAND ----------

try:
    run_bronze("workspace.cert.orders_bronze", CHK)
except Exception as e:
    print("Falhou como esperado:\n", str(e)[:1500])

# COMMAND ----------

# Segunda tentativa: o schema já foi atualizado no schemaLocation, então passa
run_bronze("workspace.cert.orders_bronze", CHK)
display(spark.sql("""
  SELECT o_channel, count(*) AS linhas
  FROM workspace.cert.orders_bronze GROUP BY ALL
"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Modo `rescue`: nada falha e a coluna nova vai para `_rescued_data`

# COMMAND ----------

run_bronze("workspace.cert.orders_bronze_rescue", CHK_RESCUE, evolution_mode="rescue")
display(spark.sql("""
  SELECT o_orderkey, _rescued_data
  FROM workspace.cert.orders_bronze_rescue
  WHERE _rescued_data IS NOT NULL
  LIMIT 10
"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Os quatro modos de `cloudFiles.schemaEvolutionMode`
# MAGIC
# MAGIC | Modo | Coluna nova chega | O stream |
# MAGIC |---|---|---|
# MAGIC | `addNewColumns` (padrão sem schema fixo) | Entra no schema | Falha uma vez, passa ao reiniciar |
# MAGIC | `rescue` | Vai para `_rescued_data` | Não falha; schema não muda |
# MAGIC | `failOnNewColumns` | Não entra | Falha e continua falhando até você mudar o schema ou os arquivos |
# MAGIC | `none` (padrão quando você passa schema) | É ignorada (sem `_rescued_data`, a não ser que você peça `rescuedDataColumn`) | Não falha |

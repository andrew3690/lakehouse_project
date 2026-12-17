# Databricks notebook source
# MAGIC %md
# MAGIC # Lab 2.5 — JDBC, REST e a escolha da ferramenta (1,5 h, parte conceitual)
# MAGIC
# MAGIC No Free Edition a internet de saída é restrita: a chamada REST pode ser bloqueada.
# MAGIC Escreva o padrão mesmo assim. Se falhar, leia o erro e siga para a tabela de decisão.

# COMMAND ----------

# MAGIC %md
# MAGIC ## REST paginado → DataFrame → append na bronze

# COMMAND ----------

import requests
from pyspark.sql import functions as F

URL = "https://jsonplaceholder.typicode.com/posts"  # API pública de teste


def fetch_all(url, page_size=20, max_pages=10):
    rows, page = [], 1
    while page <= max_pages:
        resp = requests.get(url, params={"_page": page, "_limit": page_size}, timeout=10)
        resp.raise_for_status()
        batch = resp.json()
        if not batch:  # acabou a paginação
            break
        rows.extend(batch)
        page += 1
    return rows


try:
    dados = fetch_all(URL)
    df = (spark.createDataFrame(dados)
          .withColumn("_ingest_ts", F.current_timestamp())
          .withColumn("_source", F.lit(URL)))
    df.write.mode("append").saveAsTable("workspace.cert.api_posts_bronze")
    print(f"{len(dados)} registros gravados em workspace.cert.api_posts_bronze")
except Exception as e:
    print("Chamada REST bloqueada/falhou (esperado no Free Edition):", e)

# COMMAND ----------

# MAGIC %md
# MAGIC ## JDBC com segredo (só estude: não há banco acessível no Free Edition)
# MAGIC
# MAGIC Usuário e senha **nunca** no código: vêm de um secret scope.
# MAGIC ```bash
# MAGIC databricks secrets create-scope cert
# MAGIC databricks secrets put-secret cert jdbc_user
# MAGIC databricks secrets put-secret cert jdbc_password
# MAGIC ```

# COMMAND ----------

EXECUTAR_JDBC = False  # troque para True só se tiver um banco acessível

if EXECUTAR_JDBC:
    jdbc_df = (spark.read.format("jdbc")
               .option("url", "jdbc:postgresql://meu-host:5432/vendas")
               .option("dbtable", "public.pedidos")
               .option("user", dbutils.secrets.get("cert", "jdbc_user"))
               .option("password", dbutils.secrets.get("cert", "jdbc_password"))
               .option("fetchsize", 10000)
               # leitura paralela por faixa de chave:
               .option("partitionColumn", "id").option("lowerBound", 1)
               .option("upperBound", 1_000_000).option("numPartitions", 8)
               .load())
    jdbc_df.write.mode("append").saveAsTable("workspace.cert.pedidos_jdbc_bronze")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Tabela de decisão
# MAGIC
# MAGIC | Situação | Ferramenta |
# MAGIC |---|---|
# MAGIC | Muitos arquivos chegando sem parar em storage, schema mudando | Auto Loader |
# MAGIC | Carga incremental simples de alguns milhares de arquivos, em SQL | COPY INTO |
# MAGIC | SaaS ou banco corporativo (Salesforce, SQL Server) com CDC | Lakeflow Connect, conector gerenciado |
# MAGIC | Arquivo pequeno vindo do computador | Upload de arquivo local |
# MAGIC | Fonte sem conector, via API | Notebook com cliente REST ou JDBC, orquestrado por um job |
# MAGIC | Ferramenta de terceiros já usada pela empresa | Conector de parceiro (Partner Connect) |

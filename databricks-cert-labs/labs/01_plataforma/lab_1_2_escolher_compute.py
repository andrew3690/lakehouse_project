# Databricks notebook source
# MAGIC %md
# MAGIC # Lab 1.2 — escolher o compute (1 h, parte conceitual)
# MAGIC
# MAGIC 1. Rode a agregação abaixo **neste notebook em serverless** e anote o tempo (inclusive o de partida).
# MAGIC 2. Copie a consulta SQL da célula 3 para o **SQL Editor**, escolha o *Serverless Starter Warehouse*
# MAGIC    (o único 2X-Small do Free Edition) e rode.
# MAGIC 3. Compare no **Query History** (menu lateral) o tempo de cada execução e onde ela rodou.

# COMMAND ----------

import time
from pyspark.sql import functions as F

t = time.time()
res = (spark.table("samples.tpch.lineitem")
       .groupBy("l_returnflag", "l_linestatus")
       .agg(F.sum("l_quantity").alias("qtd"),
            F.sum("l_extendedprice").alias("receita"),
            F.avg("l_discount").alias("desconto_medio"),
            F.count("*").alias("linhas"))
       .orderBy("l_returnflag", "l_linestatus")
       .collect())
print(f"Notebook serverless: {time.time() - t:.1f}s")
display(spark.createDataFrame(res))

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Mesma consulta para colar no SQL Editor (warehouse)
# MAGIC SELECT l_returnflag, l_linestatus,
# MAGIC        SUM(l_quantity)       AS qtd,
# MAGIC        SUM(l_extendedprice)  AS receita,
# MAGIC        AVG(l_discount)       AS desconto_medio,
# MAGIC        COUNT(*)              AS linhas
# MAGIC FROM samples.tpch.lineitem
# MAGIC GROUP BY ALL
# MAGIC ORDER BY ALL;

# COMMAND ----------

# MAGIC %md
# MAGIC ## Tabela que a prova cobra
# MAGIC
# MAGIC | Compute | Quando usar | Ponto de atenção |
# MAGIC |---|---|---|
# MAGIC | Serverless SQL warehouse | BI e SQL ad hoc com muitos usuários simultâneos | Escala por concorrência; partida em segundos |
# MAGIC | Serverless para notebooks e jobs | Python e SQL sem gerenciar cluster | Só Python e SQL; sem RDD e sem JAR |
# MAGIC | Job compute (clássico) | Jobs agendados com configuração própria | DBU mais barato que all-purpose; nasce e morre com o job |
# MAGIC | All-purpose (clássico) | Desenvolvimento interativo compartilhado | DBU mais caro; esquecer ligado custa caro |
# MAGIC | Pro / classic SQL warehouse | SQL quando serverless não está disponível | Partida mais lenta |
# MAGIC
# MAGIC **Questão de exemplo do guia:** muitos usuários fazendo SQL ad hoc ao mesmo tempo → **Serverless SQL warehouse**.
# MAGIC
# MAGIC ## Perguntas para fixar
# MAGIC * Um job noturno de ETL deve rodar em all-purpose ou job compute? Por quê?
# MAGIC * O que muda no custo com o auto-termination?

# Databricks notebook source
# MAGIC %md
# MAGIC # gerador_lib — só definições, sem efeito colateral
# MAGIC
# MAGIC É o código do Lab 0 do PDF, separado em funções. Os outros labs fazem
# MAGIC `%run ../00_setup/gerador_lib` e chamam `drop_batch(n)` sem regravar o lote 1.
# MAGIC
# MAGIC Cada chamada de `drop_batch` grava em `/Volumes/workspace/cert/landing/orders`
# MAGIC um lote de pedidos em JSON aninhado, com **10 linhas de preço nulo** e **10 duplicatas** de propósito.

# COMMAND ----------

from pyspark.sql import functions as F

BASE = "/Volumes/workspace/cert/landing"
orders = spark.table("samples.tpch.orders")
items = spark.table("samples.tpch.lineitem")


def drop_batch(seed, frac=0.0005, extra_col=False):
    """Grava um lote de pedidos (JSON aninhado) com nulos e duplicatas de propósito."""
    o = orders.sample(fraction=frac, seed=seed)
    li = (
        items.join(o.select(F.col("o_orderkey").alias("l_orderkey")), "l_orderkey")
        .groupBy("l_orderkey")
        .agg(
            F.collect_list(
                F.struct("l_linenumber", "l_partkey", "l_quantity", "l_extendedprice", "l_discount")
            ).alias("items")
        )
    )
    df = o.join(li, o.o_orderkey == li.l_orderkey).drop("l_orderkey")
    dirty = df.limit(10).withColumn("o_totalprice", F.lit(None).cast("decimal(18,2)"))
    dups = df.limit(10)
    out = df.unionByName(dirty).unionByName(dups)
    if extra_col:  # usado no lab 2.3 (schema evolution)
        out = out.withColumn("o_channel", F.lit("web"))
    out.write.mode("append").json(f"{BASE}/orders")
    print(f"Lote seed={seed} frac={frac} extra_col={extra_col} gravado em {BASE}/orders")


def write_customers():
    """CSV de clientes usado nos labs 2.1 e 3.2."""
    (spark.table("samples.tpch.customer")
        .write.mode("overwrite").option("header", True)
        .csv(f"{BASE}/customers"))
    print(f"Clientes gravados em {BASE}/customers")

# Databricks notebook source
# MAGIC %md
# MAGIC # Lab 7.2 — GRANT e REVOKE na hierarquia (1,5 h)
# MAGIC
# MAGIC 1. Tente criar o grupo `analistas` em **Settings > Identity and access > Groups**.
# MAGIC    Se o Free Edition não permitir, o notebook usa o seu próprio usuário como principal.

# COMMAND ----------

me = spark.sql("SELECT current_user()").first()[0]
grupo = "analistas"

grupo_existe = True
try:
    spark.sql(f"GRANT USE CATALOG ON CATALOG workspace TO `{grupo}`")
except Exception as e:
    grupo_existe = False
    print(f"Grupo `{grupo}` indisponível ({str(e)[:120]}...). Usando `{me}`.")

principal = grupo if grupo_existe else me
print("principal:", principal)

# COMMAND ----------

comandos = [
    f"GRANT USE CATALOG ON CATALOG workspace TO `{principal}`",
    f"GRANT USE SCHEMA ON SCHEMA workspace.cert TO `{principal}`",
    f"GRANT SELECT ON TABLE workspace.cert.orders_silver TO `{principal}`",
]
for c in comandos:
    print(c)
    spark.sql(c)

display(spark.sql("SHOW GRANTS ON TABLE workspace.cert.orders_silver"))

# COMMAND ----------

spark.sql(f"REVOKE SELECT ON TABLE workspace.cert.orders_silver FROM `{principal}`")
display(spark.sql("SHOW GRANTS ON TABLE workspace.cert.orders_silver"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Herança: `GRANT SELECT` no schema vale para tabelas atuais e futuras

# COMMAND ----------

spark.sql(f"GRANT SELECT ON SCHEMA workspace.cert TO `{principal}`")
spark.sql("CREATE OR REPLACE TABLE workspace.cert.tabela_futura AS SELECT 1 AS x")

# O SELECT herdado do schema aparece na tabela criada depois do GRANT
display(spark.sql("SHOW GRANTS ON TABLE workspace.cert.tabela_futura"))

# COMMAND ----------

spark.sql(f"REVOKE SELECT ON SCHEMA workspace.cert FROM `{principal}`")
spark.sql("DROP TABLE IF EXISTS workspace.cert.tabela_futura")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Por que `SELECT` sozinho não basta
# MAGIC Para ler `workspace.cert.orders_silver`, o principal precisa de **`USE CATALOG`** em `workspace`,
# MAGIC **`USE SCHEMA`** em `cert` **e** `SELECT` na tabela (ou herdado do schema/catálogo).
# MAGIC
# MAGIC ## 4. DENY
# MAGIC * O comando `DENY` clássico só vale para o **hive_metastore** (table ACLs legadas).
# MAGIC * No Unity Catalog, a negação existe como **política ABAC DENY (Beta)**, que sempre vence qualquer GRANT.
# MAGIC * `REVOKE` só remove um privilégio que foi concedido explicitamente; não "nega" o que vem herdado.

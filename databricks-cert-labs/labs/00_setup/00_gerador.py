# Databricks notebook source
# MAGIC %md
# MAGIC # 00_gerador — grava um lote de pedidos
# MAGIC
# MAGIC * Rodando à mão: usa os widgets (padrão `seed=1`). **Rode com seed 1 uma única vez** no Lab 0;
# MAGIC   rodar de novo com o mesmo seed só duplica o lote.
# MAGIC * Rodando no job `cert_orders` (Lab 4.1): o parâmetro de job `seed` chega aqui como widget
# MAGIC   (`{{job.parameters.seed}}`). O parâmetro `frac` é usado no Lab 6.1 para um lote 10x maior.
# MAGIC * No Lab 4.2 (For each) este mesmo notebook roda para os seeds `[10, 11, 12]`.

# COMMAND ----------

# MAGIC %run ./gerador_lib

# COMMAND ----------

dbutils.widgets.text("seed", "1")
dbutils.widgets.text("frac", "0.0005")
dbutils.widgets.dropdown("extra_col", "false", ["false", "true"])

seed = int(dbutils.widgets.get("seed"))
frac = float(dbutils.widgets.get("frac"))
extra_col = dbutils.widgets.get("extra_col") == "true"

# COMMAND ----------

drop_batch(seed, frac=frac, extra_col=extra_col)

# COMMAND ----------

# O CSV de clientes só precisa ser gravado no Lab 0 (seed 1).
if seed == 1:
    write_customers()

# COMMAND ----------

display(dbutils.fs.ls(f"{BASE}/orders"))

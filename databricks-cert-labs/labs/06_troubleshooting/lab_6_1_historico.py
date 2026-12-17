# Databricks notebook source
# MAGIC %md
# MAGIC # Lab 6.1 — histórico de execuções (1 h)
# MAGIC
# MAGIC 1. Rode o job `cert_orders` cinco vezes com seeds diferentes; numa delas, `frac=0.005`
# MAGIC    (lote 10x maior). A célula abaixo faz isso pelo SDK, uma execução por vez
# MAGIC    (ou rode pela interface com *Run now with different parameters*).
# MAGIC 2. Na aba **Runs** do job, compare as durações com a média. Ache a execução fora do padrão e a task
# MAGIC    responsável (clique na barra da execução → *Task run details*).
# MAGIC 3. No pipeline do Lab 3.5, veja status, tempo de cada tabela e registros descartados.
# MAGIC 4. Se as system tables estiverem liberadas, rode as consultas do final.

# COMMAND ----------

from databricks.sdk import WorkspaceClient

w = WorkspaceClient()
job_id = next(j.job_id for j in w.jobs.list(name="cert_orders"))

execucoes = [
    {"seed": "20"},
    {"seed": "21"},
    {"seed": "22", "frac": "0.005"},  # a execução fora do padrão
    {"seed": "23"},
    {"seed": "24"},
]

for params in execucoes:
    run = w.jobs.run_now(job_id=job_id, job_parameters=params).result()
    dur = (run.end_time - run.start_time) / 1000
    print(f"{params} -> {run.state.result_state} em {dur:.0f}s  ({run.run_page_url})")

# COMMAND ----------

# MAGIC %md
# MAGIC ## System tables: taxa de falha e duração média por job

# COMMAND ----------

# MAGIC %sql
# MAGIC WITH runs AS (
# MAGIC   SELECT job_id, run_id,
# MAGIC          min(period_start_time)                   AS inicio,
# MAGIC          max(period_end_time)                     AS fim,
# MAGIC          max_by(result_state, period_end_time)    AS resultado
# MAGIC   FROM system.lakeflow.job_run_timeline
# MAGIC   WHERE period_start_time >= current_date() - INTERVAL 30 DAYS
# MAGIC   GROUP BY ALL
# MAGIC ),
# MAGIC nomes AS (
# MAGIC   SELECT job_id, max_by(name, change_time) AS nome
# MAGIC   FROM system.lakeflow.jobs
# MAGIC   GROUP BY job_id
# MAGIC )
# MAGIC SELECT n.nome, r.job_id,
# MAGIC        count(*)                                                        AS execucoes,
# MAGIC        round(avg(timestampdiff(SECOND, inicio, fim)), 1)               AS duracao_media_s,
# MAGIC        round(100 * count_if(resultado IN ('FAILED', 'ERROR', 'TIMED_OUT')) / count(*), 1) AS taxa_falha_pct
# MAGIC FROM runs r LEFT JOIN nomes n USING (job_id)
# MAGIC WHERE resultado IS NOT NULL
# MAGIC GROUP BY ALL
# MAGIC ORDER BY execucoes DESC;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Execução fora do padrão: duração vs média do job
# MAGIC WITH runs AS (
# MAGIC   SELECT job_id, run_id,
# MAGIC          timestampdiff(SECOND, min(period_start_time), max(period_end_time)) AS duracao_s
# MAGIC   FROM system.lakeflow.job_run_timeline
# MAGIC   WHERE period_start_time >= current_date() - INTERVAL 30 DAYS
# MAGIC   GROUP BY ALL
# MAGIC )
# MAGIC SELECT *, round(duracao_s / avg(duracao_s) OVER (PARTITION BY job_id), 2) AS vezes_a_media
# MAGIC FROM runs
# MAGIC ORDER BY vezes_a_media DESC
# MAGIC LIMIT 10;

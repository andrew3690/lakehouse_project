# Domínio 4 — Lakeflow Jobs (16%)

Pense num job como uma DAG do Airflow: tasks, dependências, retries e gatilhos.
Questões de exemplo do guia: arquivos chegando em horários imprevisíveis → **gatilho de chegada de
arquivo**; task dando "Timed Out" → **ajustar o limite de duração da task**.

Os notebooks das tasks estão em `notebooks/`. O arquivo `cert_orders_job.yml` mostra o job pronto,
para você conferir o que montou na interface.

## Lab 4.1 — o job do projeto (2 h)

**Jobs & Pipelines > Create > Job**, nome `cert_orders`, todas as tasks em **Serverless**.
Em *Job parameters*, crie `seed` (padrão `100`) e `frac` (padrão `0.0005`).

| # | Task | Tipo | Aponta para | Depende de |
|---|---|---|---|---|
| 1 | `gerar_lote` | Notebook | `labs/00_setup/00_gerador` com `seed = {{job.parameters.seed}}` | — |
| 2 | `bronze` | Notebook | `labs/04_jobs/notebooks/01_bronze` | `gerar_lote` |
| 3 | `pipeline` | Pipeline | pipeline do Lab 3.5 (`cert_orders_sdp`) | `bronze` |
| 4 | `checagem` | Notebook (SQL) | `labs/04_jobs/notebooks/checagem` | `pipeline` |
| 5 | `dashboard` (opcional) | Dashboard | dashboard sobre `receita_mensal` | `checagem` |

O parâmetro de job chega no notebook como widget: `dbutils.widgets.get("seed")`.
Rode o job, abra o grafo de tasks e confira tempo e status de cada uma.

## Lab 4.2 — retries, timeout e condicionais (2 h)

1. **Retries** em `bronze`: 2 tentativas, intervalo mínimo de 1 minuto. Para forçar a falha, rode
   com o parâmetro da task `forcar_falha = true` (ou aponte `landing` para um caminho errado) e veja
   as tentativas no histórico. Volte para `false`.
2. **Timeout** em `checagem`: 30 segundos. Aponte a task para `notebooks/checagem_pesada` e veja o
   status **Timed Out**. Volte para `checagem` e ajuste o limite.
3. `01_bronze` já publica `dbutils.jobs.taskValues.set("linhas", n)`.
4. **If/else condition** `tem_dados`: `{{tasks.bronze.values.linhas}} > 0`.
   Ramo *true* → `pipeline`; ramo *false* → `notebooks/sem_dados`.
5. **Run if**: teste `All succeeded`, `At least one failed`, `All done`, `None failed`.
   Crie `alerta` (`notebooks/alerta`) dependendo de todas e com *Run if = At least one failed*.
6. **For each** `lotes_extras`: entradas `[10, 11, 12]`, task interna = `00_gerador` com
   `seed = {{input}}`. Concorrência ≤ 5 (limite do Free Edition). Depois de ver funcionar, remova
   a task: senão cada execução do job (inclusive as 5 do Lab 6.1) regrava os lotes 10–12.

## Lab 4.3 — gatilhos (1,5 h)

1. **Agendado:** *Add trigger > Scheduled*, cron diário; depois **Pause**.
2. **Chegada de arquivo:** *Add trigger > File arrival*, URL `/Volumes/workspace/cert/landing/orders/`.
   Rode `drop_batch(5)` (num notebook: `%run ../00_setup/gerador_lib` e depois `drop_batch(5)`) e veja
   o job disparar sozinho.
3. **Atualização de tabela:** crie o job `cert_relatorio` com a task `notebooks/relatorio` e
   gatilho *Table update* em `workspace.cert.orders_silver_sdp`.
4. **Remova os gatilhos** ao final para não gastar a cota.

## Lab 4.4 — escolher o gatilho certo (30 min, conceitual)

| Situação | Gatilho |
|---|---|
| Relatório que precisa estar pronto todo dia às 7h | Agendado (cron) |
| Arquivos chegam em horários imprevisíveis | Chegada de arquivo |
| Job que depende de outra tabela ser atualizada | Atualização de tabela |
| Dados precisam ser processados o tempo todo | Contínuo |

**Perguntas para fixar:** qual a diferença entre retry e timeout? Por que um gatilho baseado em
dados evita jobs rodando sem nada para processar?

# cert-databricks-labs

Labs práticos para a prova **Databricks Certified Data Engineer Associate** (sábado, 23/01/2027:
45 questões que contam nota, 90 minutos), seguindo o exam guide de agosto de 2026.

Todos os labs rodam no **Databricks Free Edition** e formam um único projeto: um mini-lakehouse de
pedidos montado sobre `samples.tpch`, que passa por bronze, silver, gold, job, bundle e governança,
na mesma ordem dos domínios da prova.

## Como levar para o Databricks

**Opção A — Git folder (recomendada, é o próprio Lab 5.1)**
1. Suba este repositório para o seu GitHub (`cert-databricks-labs`).
2. No Databricks: **Settings > Linked accounts** → conecte o GitHub.
3. **Workspace > Create > Git folder** → cole a URL do repositório.

**Opção B — Databricks CLI a partir do seu PC**
```bash
databricks auth login --host https://<seu-workspace>.cloud.databricks.com
databricks workspace import-dir ./labs /Workspace/Users/<seu-email>/cert-databricks-labs
```

Os notebooks estão em formato **source** (`.py` / `.sql` começando com `# Databricks notebook source`):
o Databricks abre como notebook e o Git mostra diffs legíveis.

## Estrutura

```
labs/
  00_setup/            Lab 0: schema, volume e gerador de lotes (00_gerador + gerador_lib)
  01_plataforma/       Labs 1.1 e 1.2
  02_ingestao/         Labs 2.1 a 2.5
  03_transformacao/    Labs 3.1 a 3.4, e lab_3_5_pipeline/ (arquivos do pipeline SDP) + notebook de apoio
  04_jobs/             Labs 4.1 a 4.4: README com o roteiro, notebooks das tasks e YAML de referência do job
  05_cicd/             Labs 5.1 a 5.3: README e cert_orders_bundle/ (databricks.yml + src/)
  06_troubleshooting/  Labs 6.1 a 6.4
  07_governanca/       Labs 7.1 a 7.4
  99_limpeza.sql
.github/workflows/deploy.yml   Lab 5.3 (CI do bundle)
docs/
  respostas_perguntas.md        respostas das "Perguntas para fixar"
  comandos_vespera.md           comandos, 10 questões de exemplo e checklist
```

## Domínios, pesos e onde está cada lab

| Domínio | Peso | Labs | Horas | Pasta |
|---|---|---|---|---|
| 3. Transformação e modelagem | 22% | 3.1 a 3.5 | 9 h | `labs/03_transformacao` |
| 2. Ingestão e carga | 21% | 2.1 a 2.5 | 8 h | `labs/02_ingestao` |
| 4. Lakeflow Jobs | 16% | 4.1 a 4.4 | 6 h | `labs/04_jobs` |
| 7. Governança e segurança | 15% | 7.1 a 7.4 | 6 h | `labs/07_governanca` |
| 5. CI/CD | 10% | 5.1 a 5.3 | 4 h | `labs/05_cicd` |
| 6. Troubleshooting e otimização | 10% | 6.1 a 6.4 | 4 h | `labs/06_troubleshooting` |
| 1. Plataforma e compute | 6% | 1.1 a 1.2 | 2 h | `labs/01_plataforma` |

## Ordem de execução (os labs dependem uns dos outros)

| Lab | Cria / usa | Lotes gravados |
|---|---|---|
| 0 | `workspace.cert`, volume `landing`, CSV de clientes | 1 |
| 2.1 | `customers_bronze` | — |
| 2.2 | `orders_copy` | 2 |
| 2.3 | `orders_bronze`, `orders_bronze_rescue` | 3 (com `o_channel`) |
| 2.4 | `order_items_bronze` | — |
| 3.1 | `orders_silver` (usada em 3.2, 6.3 e 7.x) | — |
| 3.5 | pipeline: `orders_bronze_sdp`, `orders_silver_sdp`, `receita_mensal` | 4 |
| 4.x | job `cert_orders` (usa os notebooks de 00, 04 e o pipeline do 3.5) | seed do job, 5, 10–12 |
| 5.2 | bundle → `workspace.cert_dev.orders_bronze` | — |

Cada `drop_batch(n)` deve rodar **uma vez**: repetir o mesmo seed duplica o lote.

## O que o Free Edition limita

Só existe compute serverless, sem configuração própria de cluster. Há um único SQL warehouse 2X-Small,
no máximo 5 tasks de job rodando ao mesmo tempo e um pipeline ativo por tipo. A internet de saída é
restrita a alguns domínios. Labs marcados **(conceitual)** você estuda o comando e a decisão, sem executar.

## Ajustes em relação ao PDF original

* **Gerador** dividido em `gerador_lib` (só funções) e `00_gerador` (widgets `seed`, `frac`,
  `extra_col`). Assim os labs fazem `%run ../00_setup/gerador_lib` + `drop_batch(n)` sem regravar
  o lote 1, e o job passa `seed`/`frac` como parâmetros.
* **Lab 2.3:** `writeStream` com `.option("mergeSchema", "true")`. Sem isso, a tabela Delta de
  destino recusa a coluna nova mesmo depois de o Auto Loader evoluir o schema. O stream em modo
  `rescue` é iniciado **antes** do lote 3, senão a inferência inicial já incluiria `o_channel`.
* **Lab 3.1:** o "lote novo" do `MERGE` é uma temp view (5 pedidos alterados + pedidos novos do
  tpch), para não sujar o volume de pouso.
* **Lab 3.5:** a silver em Python (`orders_silver_sdp_py`) entra no mesmo pipeline do SQL, por causa
  do limite de um pipeline ativo.
* **Lab 5.2:** notebook do bundle em `.py` (não `.ipynb`) e `workspace.root_path` no target `prod`,
  exigido pelo modo production quando não há `run_as`.

## Cronograma até a prova

Blocos: cerca de 65 h (20 manhãs de 2,5 h, segunda a quinta, 5h45–8h15, sem 24/12 e 31/12, e
5 sábados de 3 h). Os labs ocupam uns 40 h; o resto fica para simulados e revisão.

| Quando | Bloco | O que fazer |
|---|---|---|
| Qua–qui, 16–17/12 | 2 manhãs | Lab 0, labs 1.1 e 1.2 |
| Sáb, 19/12 | Tarde | Simulado de diagnóstico (90 min) e revisão dos erros |
| Seg–qua, 21–23/12 | 3 manhãs | Labs 2.1, 2.2, 2.3 e 2.4 |
| Sáb, 26/12 | Tarde | Lab 2.5 e questões do domínio 2 |
| Seg–qua, 28–30/12 | 3 manhãs | Labs 3.1, 3.2, 3.3 e 3.4 |
| Sáb, 02/01 | Tarde | Revisão dos domínios 2 e 3, refazendo os pontos fracos |
| Seg–qui, 04–07/01 | 4 manhãs | Lab 3.5 e labs 4.1 a 4.4 |
| Sáb, 09/01 | Tarde | Labs 5.1 e 5.2 |
| Seg–qui, 11–14/01 | 4 manhãs | Lab 5.3, labs 6.1 a 6.4, labs 7.1 a 7.3 |
| Sáb, 16/01 | Tarde | Lab 7.4 e simulado 2 |
| Seg, 18/01 | Manhã | Simulado 3 |
| Ter–qui, 19–21/01 | 3 manhãs | Refazer os labs dos domínios com mais erros e revisar a lista de comandos |
| Sex, 22/01 | Livre | Descanso |
| **Sáb, 23/01** | **Prova** | |

Se um bloco atrasar, corte primeiro os labs conceituais: eles cabem numa leitura rápida na semana
de revisão. Faça três simulados cronometrados (19/12, 16/01 e 18/01), atualizados para a versão da
prova de 4 de maio de 2026. Anote cada erro com o domínio e o lab correspondente.

## Fontes

* Exam guide Data Engineer Associate, agosto de 2026
* Limitações do Databricks Free Edition
* Configurações do Spark aceitas no serverless
* Spark Declarative Pipelines em Python
* Liquid Clustering
* Políticas ABAC

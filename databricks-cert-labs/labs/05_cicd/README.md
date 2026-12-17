# Domínio 5 — CI/CD (10%)

Os Databricks Asset Bundles foram renomeados para **Declarative Automation Bundles** em março de 2026,
mas o comando continua `databricks bundle` e a sigla continua DAB.
Questão de exemplo do guia: segredo num deploy de bundle → **variável do bundle definida pelo
ambiente**, nunca um `spark.conf.set` no código.

## Lab 5.1 — Git folders (1 h)

1. O repositório do GitHub é este (`cert-databricks-labs`). No Databricks, conecte a conta em
   **Settings > Linked accounts** (GitHub App ou token pessoal).
2. **Workspace > Create > Git folder**, cole a URL do repositório. Todos os notebooks dos labs já
   aparecem lá.
3. No Git folder, crie a branch `feature/silver`, altere `labs/03_transformacao/lab_3_1_bronze_silver`
   (por exemplo, um comentário), faça **commit & push** pela interface.
4. Abra o pull request no GitHub, faça o merge e depois **Pull** na branch `main` dentro do Databricks.

## Lab 5.2 — o bundle do projeto (2 h)

O bundle está em `cert_orders_bundle/` (`databricks.yml` + `src/01_bronze.py`).
No Databricks, abra um **Web terminal** no Git folder (ou use o CLI no seu PC, com
`databricks auth login --host <url-do-workspace>`):

```bash
cd labs/05_cicd/cert_orders_bundle
databricks bundle validate -t dev
databricks bundle deploy -t dev
databricks bundle run -t dev cert_orders
```

1. Veja no workspace que o modo `development` prefixou o job com `[dev <seu_usuario>]` e pausou
   agendamentos.
2. Troque o schema sem mexer no arquivo: `--var="schema=cert_teste"` ou `BUNDLE_VAR_schema=cert_teste`.
3. `databricks bundle deploy -t prod` e compare. Anote os avisos do modo `production`
   (o `databricks.yml` já traz o `root_path` que ele exige quando não há `run_as`).
4. `databricks bundle destroy -t dev` para limpar.

## Lab 5.3 — o bundle em um pipeline de CI (1 h, opcional)

O workflow está em `.github/workflows/deploy.yml` (na raiz do repositório):
`databricks bundle validate` em todo PR e `databricks bundle deploy -t prod` no merge para `main`.
Host e token ficam nos secrets do GitHub (`DATABRICKS_HOST`, `DATABRICKS_TOKEN`). Se o Free Edition
não liberar token pessoal, entenda o fluxo pelo YAML.

**Perguntas para fixar:** qual a diferença entre `mode: development` e `mode: production`? Onde ficam
os valores específicos de cada ambiente? Por que segredo nunca vai escrito no `databricks.yml`?

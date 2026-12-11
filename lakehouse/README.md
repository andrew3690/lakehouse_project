# Lakehouse stack

Spark + Delta Lake + Hive metastore, with the Spark master in k3s and workers on
the server (`spark-worker-local`) and on the phones (Termux, started by Ansible).

| Piece | Where | Manifest / file |
|---|---|---|
| Spark master (UI `:30080`, cluster `:30077`) | k3s | `kubernetes/apps/lakehouse/spark-master.yaml` |
| Local Spark worker | k3s | `kubernetes/apps/lakehouse/spark-worker.yaml` |
| Phone workers | Termux | `ansible/roles/spark_worker_termux` |
| JupyterLab (`:8888`) | k3s | `kubernetes/apps/lakehouse/jupyter.yaml` |
| Metastore (Postgres, `:5432`) | k3s | `kubernetes/apps/lakehouse/metastore-db.yaml` |
| S3 storage (MinIO, `:9000` / console `:9001`) | k3s | `kubernetes/apps/lakehouse/minio.yaml` |

## Image

Jupyter and the local worker run `lakehouse-spark:v1`, built from
`images/spark/Dockerfile` (adds the Postgres and S3 jars). k3s doesn't see
Docker's images, so build *and import* it on the server:

```bash
scripts/homelabctl images
```

## Working from your desktop

`start_workspace.sh` opens a local JupyterLab whose PySpark driver talks to the
cluster. Copy `.env.example` to `.env` first. Python deps: `requirements.txt`.

Notebooks live in `notebooks/`.

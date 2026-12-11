#!/bin/bash

# Runs a local PySpark/Jupyter session against the cluster's Spark master.
# (Inside the cluster, use the jupyter-lakehouse deployment instead.)

# 1. Paths (relative to this script, so the repo can live anywhere)
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PROJECT_DIR
export SPARK_HOME="${SPARK_HOME:-$HOME/spark}"

# 2. CARREGAR SEGREDOS (O Segredo da Segurança)
# Se existir o arquivo .env, carrega as variáveis para a memória
if [ -f "$PROJECT_DIR/.env" ]; then
    set -a # Ativa exportação automática
    source "$PROJECT_DIR/.env"
    set +a
else
    echo "ERRO: $PROJECT_DIR/.env não encontrado! Copie lakehouse/.env.example para lakehouse/.env"
    exit 1
fi

# 3. Validar se as variáveis críticas existem
if [ -z "$SPARK_MASTER_HOST" ]; then
    echo "ERRO: Variáveis de ambiente não carregadas. Verifique seu .env"
    exit 1
fi

# 4. Configurar PySpark com as variáveis do .env
export PYSPARK_DRIVER_PYTHON="$DRIVER_JUPYTER_PATH"
export PYSPARK_PYTHON="$WORKER_PYTHON_PATH"

export PYSPARK_DRIVER_PYTHON_OPTS="lab --ip=0.0.0.0 --port=8888 --no-browser --notebook-dir=$PROJECT_DIR/notebooks"

echo ">>> Iniciando Lakehouse ..."
echo ">>> Master: spark://$SPARK_MASTER_HOST:$SPARK_MASTER_PORT"

# 5. Iniciar Spark (Usando variáveis, sem hardcode!)
"$SPARK_HOME/bin/pyspark" \
--master "spark://$SPARK_MASTER_HOST:$SPARK_MASTER_PORT" \
--conf "spark.sql.extensions=io.delta.sql.DeltaSparkSessionExtension" \
--conf "spark.sql.catalog.spark_catalog=org.apache.spark.sql.delta.catalog.DeltaCatalog" \
--conf "spark.executor.memory=512m" \
--conf "spark.executor.cores=2"

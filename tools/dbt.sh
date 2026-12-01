#!/usr/bin/env bash
# Roda o dbt do venv do projeto pelo python.exe. No meu PC o Smart App Control bloqueia o dbt.exe gerado pelo
# instalador (ADR-002); o python.exe é permitido e o resultado é o mesmo.
# Uso (da raiz do repo): bash tools/dbt.sh build --select staging
set -euo pipefail
PY="${SCL_PYTHON:-$USERPROFILE/.venvs/supply-chain-lakehouse/Scripts/python.exe}"
[[ -x "$PY" ]] || PY="$(command -v python)"
cd "$(dirname "$0")/../dbt"
exec "$PY" -c "import sys; sys.argv=['dbt']+sys.argv[1:]; from dbt.cli.main import cli; cli()" "$@"

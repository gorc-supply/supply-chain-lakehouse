#!/usr/bin/env bash
# Roda o dbt do venv do projeto pelo python.exe. No meu PC o Smart App Control bloqueia o dbt.exe gerado pelo
# instalador (ADR-002); o python.exe é permitido e o resultado é o mesmo. Antes, tools/ambiente.py preenche em
# memória DATABRICKS_HOST e DATABRICKS_HTTP_PATH a partir do perfil da Databricks CLI (nada é gravado).
# Uso (de qualquer pasta): bash tools/dbt.sh build --select staging
set -euo pipefail
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
RAIZ_W="$(cygpath -w "$RAIZ" 2>/dev/null || echo "$RAIZ")"
PY="${SCL_PYTHON:-$USERPROFILE/.venvs/supply-chain-lakehouse/Scripts/python.exe}"
[[ -x "$PY" ]] || PY="$(command -v python)"
cd "$RAIZ/dbt"
export PYTHONIOENCODING=utf-8
exec "$PY" -c "
import sys
sys.path.insert(0, r'$RAIZ_W/tools')
import ambiente; ambiente.preparar()
sys.argv = ['dbt'] + sys.argv[1:]
from dbt.cli.main import cli
cli()" "$@"

"""Preenche, só em memória, as variáveis que o profiles.yml lê (DATABRICKS_HOST e DATABRICKS_HTTP_PATH),
a partir do perfil da Databricks CLI (~/.databrickscfg) e do único SQL warehouse da Free Edition.
Nada é impresso nem gravado. Variáveis já definidas no ambiente (CI) têm prioridade.
"""
from __future__ import annotations

import configparser
import json
import os
import shutil
import subprocess
from pathlib import Path

PERFIL = os.environ.get("DATABRICKS_CONFIG_PROFILE", "supply-chain-lakehouse")


def preparar() -> None:
    if os.environ.get("DATABRICKS_HOST") and os.environ.get("DATABRICKS_HTTP_PATH"):
        return
    cfg = configparser.ConfigParser()
    cfg.read(Path.home() / ".databrickscfg")
    if PERFIL not in cfg:
        return
    os.environ.setdefault("DATABRICKS_HOST", cfg[PERFIL]["host"].replace("https://", "").rstrip("/"))
    if not os.environ.get("DATABRICKS_HTTP_PATH"):
        exe = shutil.which("databricks") or "databricks"
        out = subprocess.run([exe, "warehouses", "list", "-p", PERFIL, "-o", "json"],
                             capture_output=True, text=True, check=True).stdout
        whs = json.loads(out)
        whs = whs if isinstance(whs, list) else whs.get("warehouses", [])
        if whs:
            os.environ["DATABRICKS_HTTP_PATH"] = f"/sql/1.0/warehouses/{whs[0]['id']}"

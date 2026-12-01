"""Grava em tools/sensiveis.local.txt (ignorado pelo git) os valores reais que nunca podem ir ao repo:
host do workspace, ID do workspace, ID da conta, e-mail/usuário e IDs dos SQL warehouses. Não imprime nada deles.
Usado pelo check-secrets.sh, pela máscara dos prints (cdpcap.py) e pelo pbip-sanitize.ps1.
Uso: python tools/coletar_sensiveis.py [perfil]
"""
from __future__ import annotations

import configparser
import json
import shutil
import subprocess
import sys
from pathlib import Path

PERFIL = sys.argv[1] if len(sys.argv) > 1 else "supply-chain-lakehouse"
DESTINO = Path(__file__).with_name("sensiveis.local.txt")


def cli(*args: str):
    exe = shutil.which("databricks") or "databricks"
    out = subprocess.run([exe, *args, "-p", PERFIL, "-o", "json"], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


cfg = configparser.ConfigParser()
cfg.read(Path.home() / ".databrickscfg")
sec = cfg[PERFIL]
host = sec["host"].replace("https://", "").rstrip("/")
termos = {host, host.split(".")[0], sec.get("workspace_id", ""), sec.get("account_id", "")}
me = cli("current-user", "me")
termos |= {me.get("userName", ""), me.get("id", "")}
for e in me.get("emails", []):
    termos.add(e.get("value", ""))
nome = me.get("displayName", "")
if nome and "@" not in nome:
    termos.add(nome)
whs = cli("warehouses", "list")
whs = whs if isinstance(whs, list) else whs.get("warehouses", [])
for w in whs:
    termos.add(w["id"])
antigos = set()
if DESTINO.exists():
    antigos = {l.strip() for l in DESTINO.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")}
termos = sorted({t for t in termos | antigos if t and len(t) >= 4}, key=len, reverse=True)
DESTINO.write_text("# gerado por tools/coletar_sensiveis.py; NUNCA versionar\n" + "\n".join(termos) + "\n", encoding="utf-8")
print(f"{len(termos)} termos sensíveis gravados em {DESTINO.name}; {len(whs)} warehouse(s) na conta")

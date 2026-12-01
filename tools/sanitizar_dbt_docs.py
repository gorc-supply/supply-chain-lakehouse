"""Monta o site do dbt docs em docs/dbt-site/ a partir de dbt/target, sem host, e-mail nem IDs.

Por que existe: no catalog.json o dbt-databricks junta as "Table Properties" do Delta ao comentário de cada tabela,
e uma delas carrega o ID da conta. O manifest.json também guarda o caminho local do projeto.

O que faz:
  1. corta o trecho "Table Properties: [...]" dos comentários do catalog;
  2. troca por "****" os termos de tools/sensiveis.local.txt, hosts *.cloud.databricks.com, HTTP paths de warehouse,
     e-mails e o caminho absoluto do repositório;
  3. grava index.html + manifest.json + catalog.json em docs/dbt-site/ (o index.html busca os JSON ao lado);
  4. confere de novo e sai com erro se sobrar qualquer termo sensível.

Uso: python tools/sanitizar_dbt_docs.py   (depois de `dbt docs generate`)
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ALVO = RAIZ / "dbt" / "target"
SITE = RAIZ / "docs" / "dbt-site"
SENSIVEIS = RAIZ / "tools" / "sensiveis.local.txt"

PADROES = [
    re.compile(r"[A-Za-z0-9-]+\.cloud\.databricks\.com"),
    re.compile(r"adb-\d+\.\d+\.azuredatabricks\.net"),
    re.compile(r"/sql/1\.0/(warehouses|endpoints)/[0-9a-fA-F]+"),
    re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    re.compile(r"dapi[0-9a-f]{32}"),
]


def termos() -> list[str]:
    if not SENSIVEIS.exists():
        sys.exit("tools/sensiveis.local.txt não existe: rode tools/coletar_sensiveis.py antes")
    t = [l.strip() for l in SENSIVEIS.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
    caminhos = {str(RAIZ), str(RAIZ).replace("\\", "/"), str(RAIZ).replace("\\", "\\\\")}
    return sorted(set(t) | caminhos, key=len, reverse=True)


def limpar_texto(s: str, lista: list[str]) -> str:
    for t in lista:
        s = re.sub(re.escape(t), "****", s, flags=re.I)
    for p in PADROES:
        s = p.sub("****", s)
    return s


def limpar(o, lista):
    if isinstance(o, dict):
        return {k: limpar(v, lista) for k, v in o.items()}
    if isinstance(o, list):
        return [limpar(v, lista) for v in o]
    if isinstance(o, str):
        return limpar_texto(o, lista)
    return o


def main() -> int:
    lista = termos()
    catalog = json.loads((ALVO / "catalog.json").read_text(encoding="utf-8"))
    for secao in ("nodes", "sources"):
        for no in catalog.get(secao, {}).values():
            c = no.get("metadata", {}).get("comment")
            if c and "Table Properties:" in c:
                no["metadata"]["comment"] = c.split("Table Properties:")[0].strip() or None
            # estatísticas do Databricks trazem dono e propriedades; não acrescentam nada ao site
            no["stats"] = {k: v for k, v in no.get("stats", {}).items() if k == "has_stats"}
            no.get("metadata", {}).pop("owner", None)
    catalog = limpar(catalog, lista)
    zero = "00000000-0000-0000-0000-000000000000"
    catalog.setdefault("metadata", {})["invocation_id"] = zero
    manifest = limpar(json.loads((ALVO / "manifest.json").read_text(encoding="utf-8")), lista)
    # invocation_id e user_id (telemetria anônima do dbt) são GUIDs; não servem para nada no site público
    for k in ("invocation_id", "user_id"):
        if k in manifest.get("metadata", {}):
            manifest["metadata"][k] = zero

    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir(parents=True)
    (SITE / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False), encoding="utf-8")
    (SITE / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    shutil.copy(ALVO / "index.html", SITE / "index.html")
    (SITE / ".nojekyll").write_text("", encoding="utf-8")

    sobras = []
    for f in SITE.iterdir():
        texto = f.read_text(encoding="utf-8", errors="ignore")
        for t in lista:
            if t.lower() in texto.lower():
                sobras.append(f"{f.name}: termo '{t[:3]}…'")
        for p in PADROES:
            if p.search(texto):
                sobras.append(f"{f.name}: padrão {p.pattern[:25]}…")
    if sobras:
        print("\n".join(sobras))
        sys.exit("site do dbt docs ainda tem dado sensível; NÃO publique")
    tam = sum(f.stat().st_size for f in SITE.iterdir()) / 1024 / 1024
    print(f"docs/dbt-site/ pronto e limpo ({tam:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

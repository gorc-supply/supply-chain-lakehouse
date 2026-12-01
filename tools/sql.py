"""Roda SQL no SQL warehouse da Free Edition pela Statement Execution API (databricks-sdk), com o login OAuth da
Databricks CLI (perfil supply-chain-lakehouse). Nada de token em arquivo.

Uso:
  python tools/sql.py "SELECT 1"                          imprime o resultado
  python tools/sql.py -f docs/resultados/x.sql            roda o arquivo
  python tools/sql.py -f docs/resultados/x.sql --csv      e grava docs/resultados/x.csv ao lado
  python tools/sql.py -f arquivo.sql --sem-saida          só confere se rodou (usado na validação do estudo/)

Cada arquivo pode ter vários comandos separados por ';' em linha própria; só o último devolve o resultado.
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
import time
from pathlib import Path

from databricks.sdk import WorkspaceClient
from databricks.sdk.service.sql import Disposition, Format, StatementState

PERFIL = os.environ.get("DATABRICKS_CONFIG_PROFILE", "supply-chain-lakehouse")


def cliente() -> tuple[WorkspaceClient, str]:
    w = WorkspaceClient(profile=PERFIL)
    wh = next(iter(w.warehouses.list()))
    return w, wh.id


def executar(w: WorkspaceClient, warehouse_id: str, sql: str, catalogo: str = "workspace"):
    r = w.statement_execution.execute_statement(
        statement=sql, warehouse_id=warehouse_id, catalog=catalogo, wait_timeout="50s",
        disposition=Disposition.INLINE, format=Format.JSON_ARRAY)
    while r.status.state in (StatementState.PENDING, StatementState.RUNNING):
        time.sleep(3)
        r = w.statement_execution.get_statement(r.statement_id)
    if r.status.state != StatementState.SUCCEEDED:
        msg = r.status.error.message if r.status.error else r.status.state
        raise RuntimeError(f"SQL falhou: {msg}")
    colunas = [c.name for c in (r.manifest.schema.columns or [])] if r.manifest and r.manifest.schema else []
    linhas = list(r.result.data_array or []) if r.result else []
    # resultados grandes vêm em vários chunks
    chunk = r.result.next_chunk_index if r.result else None
    while chunk is not None:
        c = w.statement_execution.get_statement_result_chunk_n(r.statement_id, chunk)
        linhas += list(c.data_array or [])
        chunk = c.next_chunk_index
    return colunas, linhas


def dividir(sql: str) -> list[str]:
    partes, atual = [], []
    for linha in sql.splitlines():
        if linha.strip() == ";":
            partes.append("\n".join(atual)); atual = []
        else:
            atual.append(linha)
    partes.append("\n".join(atual))
    return [p.strip().rstrip(";") for p in partes if p.strip().strip(";").strip() and not all(
        l.strip().startswith("--") or not l.strip() for l in p.splitlines())]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("sql", nargs="?")
    ap.add_argument("-f", "--arquivo")
    ap.add_argument("--csv", action="store_true")
    ap.add_argument("--sem-saida", action="store_true")
    ap.add_argument("--max", type=int, default=60, help="linhas impressas no terminal")
    a = ap.parse_args()
    texto = Path(a.arquivo).read_text(encoding="utf-8") if a.arquivo else a.sql
    w, wh = cliente()
    inicio = time.time()
    colunas, linhas = [], []
    for comando in dividir(texto):
        colunas, linhas = executar(w, wh, comando)
    dur = time.time() - inicio
    if a.csv and a.arquivo:
        destino = Path(a.arquivo).with_suffix(".csv")
        with destino.open("w", newline="", encoding="utf-8") as f:
            wr = csv.writer(f)
            wr.writerow(colunas)
            wr.writerows(linhas)
        print(f"[{len(linhas)} linhas em {dur:.1f}s -> {destino.as_posix()}]")
    if a.sem_saida:
        print(f"ok ({len(linhas)} linhas, {dur:.1f}s)")
        return 0
    if colunas:
        print(" | ".join(colunas))
        for l in linhas[: a.max]:
            print(" | ".join("" if v is None else str(v) for v in l))
        if len(linhas) > a.max:
            print(f"... ({len(linhas)} linhas)")
    print(f"[{dur:.1f}s]", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

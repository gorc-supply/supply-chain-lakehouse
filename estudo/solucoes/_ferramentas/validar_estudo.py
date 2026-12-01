"""Roda cada solução de estudo/solucoes/ no SQL warehouse e grava só ok/erro em estudo/solucoes/_validacao.md
(sem os resultados, para não entregar as respostas fora das soluções).

Uso: python estudo/solucoes/_ferramentas/validar_estudo.py [--so 05,12]
"""
from __future__ import annotations

import argparse
import sys
import time
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "tools"))
import sql as sqltool  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--so", default="")
    a = ap.parse_args()
    arquivos = sorted((RAIZ / "estudo" / "solucoes").glob("[0-9][0-9]-*.sql"))
    if a.so:
        arquivos = [f for f in arquivos if f.name[:2] in a.so.split(",")]
    w, wh = sqltool.cliente()
    linhas = []
    for f in arquivos:
        inicio = time.time()
        try:
            n = 0
            for comando in sqltool.dividir(f.read_text(encoding="utf-8")):
                _, resultado = sqltool.executar(w, wh, comando)
                n = len(resultado)
            status = f"ok ({n} linhas)"
        except Exception as e:  # noqa: BLE001
            status = "erro: " + str(e).splitlines()[0][:160]
        dur = time.time() - inicio
        linhas.append((f.name, status, dur))
        print(f"{f.name:48s} {status} [{dur:.1f}s]")
    if not a.so:
        md = ["# Validação das soluções", "",
              f"Cada arquivo foi executado no SQL warehouse da Free Edition por `_ferramentas/validar_estudo.py` em "
              f"{datetime.now():%d/%m/%Y %H:%M}. Só o status fica registrado aqui, não o resultado.", "",
              "| Solução | Status | Tempo |", "|---|---|---:|"]
        md += [f"| [{n}]({n}) | {'ok' if s.startswith('ok') else 'erro'} | {d:.1f} s |" for n, s, d in linhas]
        (RAIZ / "estudo" / "solucoes" / "_validacao.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    return 0 if all(s.startswith("ok") for _, s, _ in linhas) else 1


if __name__ == "__main__":
    sys.exit(main())

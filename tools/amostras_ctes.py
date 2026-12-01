"""Roda cada CTE de um modelo compilado pelo dbt e devolve uma amostra pequena e real do que ela retorna, em Markdown.
Usado para escrever docs/sql-explicado/ sem inventar resultado intermediário.

Uso:
  python tools/amostras_ctes.py mart_demanda_semanal --filtro "serie_id = 'FOODS_3_090_CA_1'" --linhas 4
  python tools/amostras_ctes.py mart_abc_xyz --filtro "loja_id = 'CA_1'" --ordem "valor_janela DESC" --colunas serie_id,valor_janela

Para cada CTE, tenta aplicar o filtro; se a CTE não tiver a coluna, roda sem filtro. Grava em
_trabalho/amostras/<modelo>.md (fora do git) para eu escolher o que vai para o documento.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import sql as sqltool  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
COMPILADO = RAIZ / "dbt" / "target" / "compiled" / "supply_chain_lakehouse" / "models"


def achar_compilado(modelo: str) -> str:
    arqs = list(COMPILADO.rglob(f"{modelo}.sql"))
    if not arqs:
        sys.exit(f"modelo compilado não encontrado: rode `dbt compile --select {modelo}`")
    return arqs[0].read_text(encoding="utf-8")


def ctes(sql: str) -> tuple[str, list[str]]:
    """Devolve o bloco WITH ... (sem o SELECT final) e os nomes das CTEs, na ordem."""
    nomes = re.findall(r"(?im)^(?:WITH\s+)?([a-z_][a-z0-9_]*)\s+AS\s+\(", sql)
    # o SELECT final é o último SELECT no nível zero de parênteses
    nivel, ultimo = 0, None
    for m in re.finditer(r"[()]|\bSELECT\b", sql, flags=re.I):
        t = m.group(0)
        if t == "(":
            nivel += 1
        elif t == ")":
            nivel -= 1
        elif nivel == 0:
            ultimo = m.start()
    return sql[:ultimo], nomes


def tabela_md(colunas: list[str], linhas: list[list]) -> str:
    md = ["| " + " | ".join(colunas) + " |", "|" + "---|" * len(colunas)]
    for l in linhas:
        md.append("| " + " | ".join("" if v is None else str(v) for v in l) + " |")
    return "\n".join(md)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("modelo")
    ap.add_argument("--filtro", default="")
    ap.add_argument("--ordem", default="")
    ap.add_argument("--linhas", type=int, default=4)
    ap.add_argument("--colunas", default="", help="lista de colunas a mostrar (as que existirem na CTE)")
    ap.add_argument("--so", default="", help="só estas CTEs, separadas por vírgula")
    a = ap.parse_args()

    sql = achar_compilado(a.modelo)
    bloco, nomes = ctes(sql)
    if a.so:
        nomes = [n for n in nomes if n in a.so.split(",")]
    w, wh = sqltool.cliente()
    saida = [f"# Amostras das CTEs de {a.modelo}", ""]
    for nome in nomes:
        cols_pedidas = [c for c in a.colunas.split(",") if c]
        tentativas = [a.filtro, ""] if a.filtro else [""]
        for filtro in tentativas:
            where = f"WHERE {filtro}" if filtro else ""
            order = f"ORDER BY {a.ordem}" if a.ordem else ""
            consulta = f"{bloco}\nSELECT * FROM {nome} {where} {order} LIMIT {a.linhas}"
            try:
                colunas, linhas = sqltool.executar(w, wh, consulta)
            except RuntimeError as e:
                if filtro:
                    continue
                saida += [f"## `{nome}`", "", f"erro: {str(e)[:200]}", ""]
                break
            if cols_pedidas:
                idx = [i for i, c in enumerate(colunas) if c in cols_pedidas]
                if idx:
                    colunas = [colunas[i] for i in idx]
                    linhas = [[l[i] for i in idx] for l in linhas]
            saida += [f"## `{nome}` (filtro: {filtro or 'nenhum'})", "", tabela_md(colunas, linhas), ""]
            print(f"{nome}: {len(linhas)} linhas")
            break
    destino = RAIZ / "_trabalho" / "amostras" / f"{a.modelo}.md"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text("\n".join(saida), encoding="utf-8")
    print(f"-> {destino.relative_to(RAIZ).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

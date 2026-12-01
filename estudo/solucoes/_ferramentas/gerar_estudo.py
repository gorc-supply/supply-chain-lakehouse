"""Escreve estudo/NN-titulo.md (enunciados), estudo/solucoes/NN-titulo.sql (soluções comentadas), estudo/README.md e
estudo/progresso.md a partir de estudo/solucoes/_ferramentas/exercicios.py.

Uso: python estudo/solucoes/_ferramentas/gerar_estudo.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from exercicios import EXERCICIOS  # noqa: E402

RAIZ = Path(__file__).resolve().parents[3]
EST = RAIZ / "estudo"
SOL = EST / "solucoes"


def nome(e: dict) -> str:
    return f"{e['n']:02d}-{e['slug']}"


def main() -> int:
    SOL.mkdir(parents=True, exist_ok=True)
    for e in EXERCICIOS:
        tabelas = "\n".join(f"- `{t}`" for t in e["tabelas"])
        md = f"""# {e['n']:02d} · {e['titulo']}

**Nível:** {e['nivel']}

## Contexto

{e['contexto']}

## Pergunta

{e['pergunta']}

## Tabelas

{tabelas}

## Formato esperado do resultado

{e['formato']}

<details>
<summary>Dica (abra só se travar)</summary>

{e['dica']}

</details>

---

Tente primeiro. A solução comentada está em `solucoes/{nome(e)}.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).
"""
        (EST / f"{nome(e)}.md").write_text(md, encoding="utf-8", newline="\n")
        cab = (f"-- {e['n']:02d} · {e['titulo']} ({e['nivel']})\n"
               f"-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.\n\n")
        (SOL / f"{nome(e)}.sql").write_text(cab + e["sql"].strip() + "\n", encoding="utf-8", newline="\n")

    niveis = [("intermediário", "Intermediários"), ("avançado", "Avançados"), ("desafio", "Desafios")]
    linhas = ["# Estudo de SQL com os dados do projeto", "",
              "30 exercícios em cima das tabelas do próprio lakehouse (M5 no Databricks Free Edition), do intermediário ao",
              "desafio. Cada um traz o contexto de supply chain, a pergunta, as tabelas, o formato do resultado (sem os valores)",
              "e uma dica escondida. As soluções comentadas estão em [`solucoes/`](solucoes/) e só devem ser abertas depois de",
              "tentar; todas foram executadas no warehouse ([`solucoes/_validacao.md`](solucoes/_validacao.md)).", "",
              "## Como usar", "",
              "1. Abra o SQL Editor do workspace (catálogo `workspace`) ou use `python tools/sql.py \"<consulta>\"`.",
              "2. Faça na ordem sugerida abaixo; cada bloco usa o anterior.",
              "3. Travou? Abra a dica. Ainda travado? Peça ajuda ao Claude no **modo tutor** (ver [CLAUDE.md](../CLAUDE.md)):",
              "   ele dá dicas em três níveis (conceito → estrutura → trecho) e só mostra a solução se você pedir.",
              "4. Marque em [progresso.md](progresso.md).", "",
              "Cuidado com a cota da Free Edition: as consultas no fato diário (59 milhões de linhas) levam segundos, mas não",
              "deixe nenhuma rodando em loop.", ""]
    for nivel, titulo in niveis:
        linhas += [f"## {titulo}", "", "| # | Exercício | Técnicas |", "|---|---|---|"]
        for e in [x for x in EXERCICIOS if x["nivel"] == nivel]:
            linhas.append(f"| {e['n']:02d} | [{e['titulo']}]({nome(e)}.md) | {e['dica'].split('.')[0][:90]} |")
        linhas.append("")
    linhas += ["## O que os 30 cobrem", "",
               "Window functions com frames `ROWS` e `RANGE` (11, 12, 13), CTEs encadeadas (quase todos), gaps and islands",
               "(15, 26), top-N por grupo (14), deduplicação com `ROW_NUMBER`/`QUALIFY` (9), `PIVOT`/`UNPIVOT` (10, 17),",
               "joins com datas (5, 18), anti-join (6), time travel do Delta (19), corrigir uma consulta errada (20),",
               "`LEAD`/`LAG` (7, 21), percentis (22, 28), correlação (29) e uma linha de base de forecast (30).", ""]
    (EST / "README.md").write_text("\n".join(linhas), encoding="utf-8", newline="\n")

    prog = ["# Meu progresso", "", "Marque com `x` quando a sua consulta der o resultado no formato pedido **sem** abrir a solução.",
            "Se abriu a solução, marque a segunda coluna e refaça depois de uns dias.", "",
            "| Feito | Precisei da solução | # | Exercício | Nível |", "|:-:|:-:|---|---|---|"]
    prog += [f"| [ ] | [ ] | {e['n']:02d} | [{e['titulo']}]({nome(e)}.md) | {e['nivel']} |" for e in EXERCICIOS]
    (EST / "progresso.md").write_text("\n".join(prog) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(EXERCICIOS)} exercícios gerados em estudo/")
    return 0


if __name__ == "__main__":
    sys.exit(main())

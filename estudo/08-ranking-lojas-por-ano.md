# 08 · Ranking das lojas por receita em cada ano

**Nível:** intermediário

## Contexto

A diretoria pergunta se a loja líder é sempre a mesma.

## Pergunta

Em cada ano, qual a posição de cada loja em receita?

## Tabelas

- `workspace.m5_marts.fct_vendas_diarias`

## Formato esperado do resultado

`ano`, `loja_id`, `receita`, `posicao`. Uma linha por ano e loja.

<details>
<summary>Dica (abra só se travar)</summary>

`RANK()` com `PARTITION BY ano`. Pense na diferença para `DENSE_RANK` e `ROW_NUMBER` se houver empate.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/08-ranking-lojas-por-ano.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

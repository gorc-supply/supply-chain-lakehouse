# 10 · Unidades por categoria em colunas por ano

**Nível:** intermediário

## Contexto

Para colar numa apresentação, o formato 'categoria nas linhas, ano nas colunas' é o mais pedido.

## Pergunta

Quantas unidades cada categoria vendeu em cada ano de 2011 a 2016, com um ano por coluna?

## Tabelas

- `workspace.m5_marts.fct_vendas_diarias`

## Formato esperado do resultado

`categoria_id`, `a2011`, `a2012`, `a2013`, `a2014`, `a2015`, `a2016`. Uma linha por categoria.

<details>
<summary>Dica (abra só se travar)</summary>

`PIVOT (SUM(unidades) FOR ano IN (2011 AS a2011, ...))` sobre uma subconsulta com só as três colunas necessárias.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/10-pivot-categoria-ano.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

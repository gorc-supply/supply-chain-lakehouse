# 02 · Participação de cada categoria na receita do ano

**Nível:** intermediário

## Contexto

No S&OP, a primeira página costuma ser 'quanto cada família representa do faturamento'.

## Pergunta

Para cada ano, qual a receita de cada categoria e que fatia ela é da receita total daquele ano?

## Tabelas

- `workspace.m5_marts.fct_vendas_diarias`

## Formato esperado do resultado

`ano`, `categoria_id`, `receita`, `participacao_no_ano` (0 a 1). Uma linha por ano e categoria.

<details>
<summary>Dica (abra só se travar)</summary>

Dá para fazer numa consulta só: um `SUM` de agregação dentro de um `SUM() OVER (PARTITION BY ano)`.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/02-participacao-categoria-ano.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

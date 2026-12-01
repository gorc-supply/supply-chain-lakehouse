# 13 · Acumulado do ano e quanto do ano já foi vendido

**Nível:** avançado

## Contexto

Acompanhamento de meta: em cada mês, quanto do ano a categoria já vendeu.

## Pergunta

Para cada categoria em 2015, quais as unidades de cada mês, o acumulado até o mês e o acumulado como fração do total do ano?

## Tabelas

- `workspace.m5_marts.fct_vendas_diarias`

## Formato esperado do resultado

`categoria_id`, `mes`, `unidades`, `acumulado`, `pct_do_ano`. Uma linha por categoria e mês (12 por categoria).

<details>
<summary>Dica (abra só se travar)</summary>

Duas windows na mesma partição: uma com `ORDER BY mes ROWS UNBOUNDED PRECEDING` (acumulado) e outra sem `ORDER BY` (total do ano).

</details>

---

Tente primeiro. A solução comentada está em `solucoes/13-acumulado-no-ano.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

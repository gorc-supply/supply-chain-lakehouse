# 07 · Variação contra a semana anterior por categoria

**Nível:** intermediário

## Contexto

Na reunião de segunda, a pergunta é 'quanto variou contra a semana passada'.

## Pergunta

Para cada categoria (somando as lojas), quais foram as unidades das últimas 8 semanas completas e a variação percentual contra a semana anterior?

## Tabelas

- `workspace.m5_marts.mart_demanda_semanal_categoria`

## Formato esperado do resultado

`categoria_id`, `semana_walmart`, `unidades`, `unidades_semana_anterior`, `variacao_pct`. Uma linha por categoria e semana (8 por categoria).

<details>
<summary>Dica (abra só se travar)</summary>

`LAG()` precisa ser calculado **antes** de filtrar as últimas 8 semanas, senão a primeira das 8 fica sem semana anterior.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/07-semana-contra-semana.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

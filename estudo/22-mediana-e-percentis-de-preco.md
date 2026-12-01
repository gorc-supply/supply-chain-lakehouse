# 22 · Mediana e percentis de preço por departamento

**Nível:** avançado

## Contexto

Média de preço engana quando há poucos itens muito caros. Mediana e percentis mostram a distribuição.

## Pergunta

Na última semana com preço, quais o percentil 25, a mediana e o percentil 75 do preço em cada departamento (todas as lojas)?

## Tabelas

- `workspace.m5_staging.stg_m5__precos`
- `workspace.m5_marts.dim_item`

## Formato esperado do resultado

`departamento_id`, `p25`, `mediana`, `p75`, `precos`. Uma linha por departamento.

<details>
<summary>Dica (abra só se travar)</summary>

`PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY preco_venda)`. A última semana sai de uma subconsulta escalar com `MAX`.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/22-mediana-e-percentis-de-preco.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

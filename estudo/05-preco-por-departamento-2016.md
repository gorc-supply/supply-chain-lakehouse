# 05 · Preço médio por departamento em 2016

**Nível:** intermediário

## Contexto

O preço do M5 é semanal (semana Walmart). Para olhar um ano, é preciso saber quais semanas são daquele ano.

## Pergunta

Em 2016, qual o preço médio, mínimo e máximo de cada departamento, e quantos itens distintos tiveram preço?

## Tabelas

- `workspace.m5_staging.stg_m5__precos`
- `workspace.m5_marts.dim_calendario`
- `workspace.m5_marts.dim_item`

## Formato esperado do resultado

`departamento_id`, `preco_medio`, `preco_min`, `preco_max`, `itens`. Uma linha por departamento.

<details>
<summary>Dica (abra só se travar)</summary>

Monte a lista de semanas de 2016 a partir do calendário (`data_inicio_semana_walmart`) e junte com os preços; depois junte com `dim_item` para o departamento.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/05-preco-por-departamento-2016.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

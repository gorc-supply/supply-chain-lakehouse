# 16 · Quartis de preço dentro de cada categoria

**Nível:** avançado

## Contexto

Para estratégia de sortimento, os itens são divididos em faixas de preço dentro da categoria.

## Pergunta

Com o preço médio de 2015 de cada item (todas as lojas), divida os itens de cada categoria em 4 quartis e mostre a faixa de preço e quantos itens cada quartil tem.

## Tabelas

- `workspace.m5_staging.stg_m5__precos`
- `workspace.m5_marts.dim_calendario`
- `workspace.m5_marts.dim_item`

## Formato esperado do resultado

`categoria_id`, `quartil`, `itens`, `preco_min`, `preco_max`. Quatro linhas por categoria.

<details>
<summary>Dica (abra só se travar)</summary>

Primeiro o preço médio por item (CTE), depois `NTILE(4) OVER (PARTITION BY categoria_id ORDER BY preco)`, depois agregue por quartil.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/16-quartis-de-preco.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

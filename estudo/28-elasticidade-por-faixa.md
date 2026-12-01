# 28 · Elasticidade por faixa de variação de preço

**Nível:** desafio

## Contexto

Cortes pequenos e cortes grandes de preço não costumam ter o mesmo efeito.

## Pergunta

Agrupando as mudanças de preço do `mart_preco_volume` em faixas de variação (≤ -20%, -20% a -10%, -10% a -5%, 5% a 10%, 10% a 20%, > 20%), qual a mediana da variação de volume e da elasticidade, e quantas mudanças há em cada faixa?

## Tabelas

- `workspace.m5_marts.mart_preco_volume`

## Formato esperado do resultado

`faixa`, `ordem`, `mudancas`, `variacao_volume_mediana`, `elasticidade_mediana`. Uma linha por faixa.

<details>
<summary>Dica (abra só se travar)</summary>

Um `CASE` cria a faixa e outro dá a ordem; agregue com `PERCENTILE_CONT(0.5)`.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/28-elasticidade-por-faixa.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

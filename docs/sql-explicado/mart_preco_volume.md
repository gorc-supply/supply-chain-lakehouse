# `mart_preco_volume` — mudança de preço e volume antes e depois

**Pergunta de negócio:** quando o preço muda, o volume muda junto? Em planejamento isso entra como "evento de
preço" no forecast e como pergunta para o comercial: a redução vende mais o suficiente para valer?

**Grão:** série × semana em que o preço mudou pelo menos 5% (var `preco_mudanca_minima`) contra a semana anterior.
**Código:** [`mart_preco_volume.sql`](../../dbt/models/marts/mart_preco_volume.sql), macro `elasticidade_arco()`.
Amostras reais e **agregadas** (M5 inteiro): as regras do M5 não permitem republicar os dados linha a linha.

As consultas que geraram cada tabela agregada estão em
[12-agregados-sql-explicado.md](../resultados/12-agregados-sql-explicado.md).

## CTE por CTE

### 1. `semanas` e 2. `precos_com_lag`

Import das colunas usadas de `int_m5__vendas_semanais` (6.716.736 semanas de série) e
`LAG(preco_medio) OVER (PARTITION BY serie_id ORDER BY semana_walmart) AS preco_semana_anterior`.

### 3. `janelas` — cinco windows de uma vez

```sql
AVG(unidades) OVER (... ROWS BETWEEN 4 PRECEDING AND 1 PRECEDING)        AS media_unidades_antes,   -- 4 semanas antes, sem a da mudança
COUNT(*)      OVER (... ROWS BETWEEN 4 PRECEDING AND 1 PRECEDING)        AS semanas_antes,
AVG(unidades) OVER (... ROWS BETWEEN CURRENT ROW AND 3 FOLLOWING)        AS media_unidades_depois,  -- a da mudança e as 3 seguintes
MIN(dias_na_semana) OVER (... ROWS BETWEEN CURRENT ROW AND 3 FOLLOWING)  AS menor_semana_depois,
COUNT(*)      OVER (... ROWS BETWEEN CURRENT ROW AND 3 FOLLOWING)        AS semanas_depois
```

As contagens existem para o filtro seguinte: no começo da série a janela "antes" tem menos de 4 semanas, e no fim a
janela "depois" também. Os `COUNT` e o `MIN(dias_na_semana)` deixam o filtro exigir janelas cheias e semanas completas.

### 4. `mudancas_de_preco` — o filtro, como funil

`ABS(preco - preco_anterior) / preco_anterior >= 0.05 AND semanas_antes = 4 AND semanas_depois = 4 AND menor_semana_depois = 7`.
Quantas semanas sobram em cada etapa (M5 inteiro):

| etapa | semanas |
|---|---:|
| semanas de série (desde a primeira venda) | 6.716.736 |
| com preço nesta semana e na anterior | 6.686.246 |
| preço diferente da semana anterior | 78.035 |
| mudança de 5% ou mais | 57.139 |
| com as duas janelas cheias e semanas completas | **55.180** (linhas do mart) |

### 5. `SELECT` final — a elasticidade de arco

Resumo do mart por categoria e direção do preço:

| categoria | direção | mudanças | média semanal antes | média semanal depois | variação de preço mediana | com elasticidade positiva |
|---|---|---:|---:|---:|---:|---:|
| FOODS | aumento | 21.043 | 16,36 | 17,98 | +13,0% | 10.991 |
| FOODS | redução | 16.146 | 13,28 | 16,58 | -14,3% | 5.462 |
| HOBBIES | aumento | 3.456 | 8,13 | 8,13 | +11,5% | 1.879 |
| HOBBIES | redução | 2.530 | 4,04 | 7,04 | -12,3% | 674 |
| HOUSEHOLD | aumento | 6.730 | 5,88 | 6,77 | +13,4% | 3.771 |
| HOUSEHOLD | redução | 5.275 | 4,38 | 5,42 | -14,3% | 1.712 |

A tabela já carrega o aviso do mart: em FOODS, a média semanal **subiu** depois dos **aumentos** de preço (16,36 →
17,98), e mais da metade dos aumentos tem elasticidade positiva. Não quer dizer que aumentar preço vende mais; quer
dizer que alguma outra coisa (estação, tendência do item, fim de uma promoção que derrubou o preço antes) mexe no volume
na mesma janela. Nas **reduções**, o volume sobe em todas as categorias, como esperado. Na mediana
([08-preco-volume.csv](../resultados/08-preco-volume.csv)), as reduções de FOODS têm elasticidade de **-1,25** e os
aumentos, **+0,24**. É correlação, e o mart diz isso na descrição de cada coluna.

## Por que foi escrita assim

- **Elasticidade de arco (ponto médio)** em vez de variação percentual simples: com o ponto médio, subir de 1,00 para
  1,10 e descer de 1,10 para 1,00 dão o mesmo módulo. Com a variação simples, não.
- **Window com frames assimétricos** em vez de dois self-joins (um para as 4 semanas antes, outro para as 4 depois).
  O frame `CURRENT ROW AND 3 FOLLOWING` é o tipo de coisa que pouca gente usa e que resolve "olhar para a frente" sem
  junção.
- **Mediana nas consultas de resultado** (`PERCENTILE_CONT(0.5)`), não média: a elasticidade explode quando o volume
  de base é pequeno, e a média vira refém de meia dúzia de séries.

## Cuidado de performance

São cinco windows com a mesma partição e ordenação (`serie_id`, `semana_walmart`): o Spark faz um shuffle e um sort só
para todas. O filtro de mudança de preço vem **depois** das windows de propósito: se viesse antes, as janelas
"antes/depois" enxergariam só as semanas com mudança e perderiam o sentido. 8,5 s no build dos 3 estados.

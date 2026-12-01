# `mart_preco_volume` — mudança de preço e volume antes e depois

**Pergunta de negócio:** quando o preço muda, o volume muda junto? Em planejamento isso entra como "evento de
preço" no forecast e como pergunta para o comercial: a redução vende mais o suficiente para valer?

**Grão:** série × semana em que o preço mudou pelo menos 5% (var `preco_mudanca_minima`) contra a semana anterior.
**Código:** [`mart_preco_volume.sql`](../../dbt/models/marts/mart_preco_volume.sql), macro `elasticidade_arco()`.
Amostras reais da série `FOODS_3_586_TX_2`.

## CTE por CTE

### 1. `semanas` — import com as colunas usadas

| semana_walmart | unidades | preco_medio |
|---|---:|---:|
| 11101 | 460 | 1.48 |
| 11102 | 531 | 1.48 |
| 11103 | 590 | 1.48 |

### 2. `precos_com_lag`

`LAG(preco_medio) OVER (PARTITION BY serie_id ORDER BY semana_walmart) AS preco_semana_anterior`.

### 3. `janelas` — quatro windows de uma vez

```sql
AVG(unidades) OVER (... ROWS BETWEEN 4 PRECEDING AND 1 PRECEDING)        AS media_unidades_antes,   -- 4 semanas antes, sem a da mudança
COUNT(*)      OVER (... ROWS BETWEEN 4 PRECEDING AND 1 PRECEDING)        AS semanas_antes,
AVG(unidades) OVER (... ROWS BETWEEN CURRENT ROW AND 3 FOLLOWING)        AS media_unidades_depois,  -- a da mudança e as 3 seguintes
MIN(dias_na_semana) OVER (... ROWS BETWEEN CURRENT ROW AND 3 FOLLOWING)  AS menor_semana_depois,
COUNT(*)      OVER (... ROWS BETWEEN CURRENT ROW AND 3 FOLLOWING)        AS semanas_depois
```

| semana_walmart | unidades | media_unidades_antes | semanas_antes | media_unidades_depois | semanas_depois |
|---|---:|---:|---:|---:|---:|
| 11101 | 460 | (nulo) | 0 | 540.0 | 4 |
| 11102 | 531 | 460.0 | 1 | 567.0 | 4 |
| 11103 | 590 | 495.5 | 2 | 581.5 | 4 |
| 11104 | 579 | 527.0 | 3 | 607.5 | 4 |

As contagens existem para o filtro seguinte: no começo da série a janela "antes" tem menos de 4 semanas, e no fim a
janela "depois" também. Os `COUNT` e o `MIN(dias_na_semana)` deixam o filtro exigir janelas cheias e semanas completas.

### 4. `mudancas_de_preco` — o filtro

`ABS(preco - preco_anterior) / preco_anterior >= 0.05 AND semanas_antes = 4 AND semanas_depois = 4 AND menor_semana_depois = 7`.

### 5. `SELECT` final — a elasticidade de arco

Resultado real no mart:

| semana_mudanca | preco_antes | preco_depois | variacao_preco_pct | media_unidades_antes | media_unidades_depois | variacao_volume_pct | elasticidade_arco |
|---|---:|---:|---:|---:|---:|---:|---:|
| 11204 | 1.48 | 1.58 | 0.0676 | 714.25 | 804.00 | 0.1257 | 1.8089 |
| 11426 | 1.58 | 1.68 | 0.0633 | 816.25 | 800.75 | -0.0190 | -0.3125 |

A primeira linha é o exemplo perfeito do aviso do mart: o preço **subiu** 6,8% e o volume **também subiu** 12,6%,
dando elasticidade positiva (+1,81). Não quer dizer que o aumento de preço vendeu mais; quer dizer que alguma outra
coisa (estação, tendência do item, promoção de outro produto) mexeu no volume na mesma janela. No agregado
([08-preco-volume.csv](../resultados/08-preco-volume.csv)) as **reduções** de preço de FOODS têm elasticidade mediana
de **-1,25** (volume sobe quando o preço cai), enquanto os **aumentos** têm mediana **+0,24**: é a assimetria típica de
quando parte das "mudanças" é volta de promoção. É correlação, e o mart diz isso na descrição de cada coluna.

## Por que foi escrita assim

- **Elasticidade de arco (ponto médio)** em vez de variação percentual simples: com o ponto médio, subir de 1,48 para
  1,58 e descer de 1,58 para 1,48 dão o mesmo módulo. Com a variação simples, não.
- **Window com frames assimétricos** em vez de dois self-joins (um para as 4 semanas antes, outro para as 4 depois).
  O frame `CURRENT ROW AND 3 FOLLOWING` é o tipo de coisa que pouca gente usa e que resolve "olhar para a frente" sem
  junção.
- **Mediana nas consultas de resultado** (`PERCENTILE_CONT(0.5)`), não média: a elasticidade explode quando o volume
  de base é pequeno, e a média vira refém de meia dúzia de séries.

## Cuidado de performance

São cinco windows com a mesma partição e ordenação (`serie_id`, `semana_walmart`): o Spark faz um shuffle e um sort só
para todas. O filtro de mudança de preço vem **depois** das windows de propósito: se viesse antes, as janelas
"antes/depois" enxergariam só as semanas com mudança e perderiam o sentido. 8,5 s no build dos 3 estados.

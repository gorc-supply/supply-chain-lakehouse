# Agregados usados em docs/sql-explicado/

As amostras dos documentos de SQL explicado são **agregadas** (por loja, categoria, decil ou classe), porque as regras do
M5 não permitem republicar os dados linha a linha ([ADR-007](../decisions/ADR-007-uso-dos-dados-m5.md)). Abaixo, cada
consulta e o resultado que ela devolveu em 01/12/2026, rodadas com `tools/sql.py`.

## Demanda semanal agregada (FOODS, CA_1) com as windows do mart

```sql
WITH semanas AS (
  SELECT loja_id, categoria_id, semana_walmart, MIN(data_inicio_semana) AS data_inicio_semana, SUM(unidades) AS unidades, COUNT(*) AS series
  FROM workspace.m5_intermediate.int_m5__vendas_semanais WHERE loja_id = 'CA_1' AND categoria_id = 'FOODS'
  GROUP BY loja_id, categoria_id, semana_walmart),
j AS (SELECT *, YEAR(data_inicio_semana) AS ano_semana,
  AVG(unidades) OVER (ORDER BY semana_walmart ROWS BETWEEN 3 PRECEDING AND CURRENT ROW) AS mm4,
  AVG(unidades) OVER (ORDER BY semana_walmart ROWS BETWEEN 12 PRECEDING AND CURRENT ROW) AS mm13,
  LAG(unidades) OVER (ORDER BY semana_walmart) AS anterior FROM semanas)
SELECT semana_walmart, data_inicio_semana, series, unidades, ROUND(mm4,1) mm4, ROUND(mm13,1) mm13, anterior,
  SUM(unidades) OVER (PARTITION BY ano_semana ORDER BY semana_walmart ROWS UNBOUNDED PRECEDING) AS acumulado_ano
FROM j WHERE semana_walmart BETWEEN 11549 AND 11601 ORDER BY semana_walmart
```

| semana_walmart | data_inicio_semana | series | unidades | mm4 | mm13 | anterior | acumulado_ano |
|---|---|---|---|---|---|---|---|
| 11549 | 2016-01-02 | 1435 | 18807 | 17805.3 | 18444.9 | 16635 | 18807 |
| 11550 | 2016-01-09 | 1435 | 19655 | 18171.3 | 18322.7 | 18807 | 38462 |
| 11551 | 2016-01-16 | 1436 | 18923 | 18505.0 | 18274.6 | 19655 | 57385 |
| 11552 | 2016-01-23 | 1436 | 18030 | 18853.8 | 18181.5 | 18923 | 75415 |
| 11601 | 2016-01-30 | 1436 | 20494 | 19275.5 | 18310.6 | 18030 | 95909 |

## DENSE_RANK: séries e maior posição (CA_1, semana 11601)

```sql
SELECT categoria_id, COUNT(*) AS series_na_semana, MAX(ranking_unidades_categoria_loja) AS maior_posicao,
  COUNT(*) - MAX(ranking_unidades_categoria_loja) AS empates_absorvidos
FROM workspace.m5_marts.mart_demanda_semanal WHERE loja_id = 'CA_1' AND semana_walmart = 11601 GROUP BY categoria_id ORDER BY 1
```

| categoria_id | series_na_semana | maior_posicao | empates_absorvidos |
|---|---|---|---|
| FOODS | 1436 | 104 | 1332 |
| HOBBIES | 565 | 54 | 511 |
| HOUSEHOLD | 1047 | 61 | 986 |

## Pareto por decil de valor (CA_1)

```sql
SELECT decil_valor_loja, COUNT(*) series, ROUND(SUM(valor_janela),0) valor, ROUND(SUM(participacao_valor),4) participacao,
  ROUND(MAX(participacao_acumulada),4) acumulada_no_fim_do_decil, MIN(classe_abc) || '-' || MAX(classe_abc) classes
FROM workspace.m5_marts.mart_abc_xyz WHERE loja_id = 'CA_1' GROUP BY decil_valor_loja ORDER BY 1
```

| decil_valor_loja | series | valor | participacao | acumulada_no_fim_do_decil | classes |
|---|---|---|---|---|---|
| 1 | 305 | 2261713 | 0.4388 | 0.4388 | A-A |
| 2 | 305 | 829775 | 0.1610 | 0.5998 | A-A |
| 3 | 305 | 574482 | 0.1115 | 0.7113 | A-A |
| 4 | 305 | 424625 | 0.0824 | 0.7937 | A-A |
| 5 | 305 | 325936 | 0.0632 | 0.8569 | A-B |
| 6 | 305 | 258367 | 0.0501 | 0.9071 | B-B |
| 7 | 305 | 196847 | 0.0382 | 0.9452 | B-B |
| 8 | 305 | 145861 | 0.0283 | 0.9735 | B-C |
| 9 | 305 | 96959 | 0.0188 | 0.9924 | C-C |
| 10 | 304 | 39373 | 0.0076 | 1.0000 | C-C |

## Linhas e zeros na janela de 52 semanas (CA_1)

```sql
SELECT COUNT(*) linhas, COUNT(DISTINCT serie_id) series, COUNT(DISTINCT semana_walmart) semanas, COUNT_IF(unidades = 0) semanas_com_zero
FROM workspace.m5_intermediate.int_m5__vendas_semanais v
WHERE loja_id = 'CA_1' AND semana_walmart IN (SELECT semana_walmart FROM (SELECT semana_walmart, DENSE_RANK() OVER (ORDER BY semana_walmart DESC) r
  FROM workspace.m5_intermediate.int_m5__vendas_semanais WHERE dias_na_semana = 7 GROUP BY semana_walmart) WHERE r <= 52)
```

| linhas | series | semanas | semanas_com_zero |
|---|---|---|---|
| 158328 | 3049 | 52 | 30534 |

## Valor e CV por categoria (CA_1)

```sql
SELECT categoria_id, COUNT(*) series, ROUND(SUM(valor_janela),0) valor, ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY cv_semanal),3) cv_mediano
FROM workspace.m5_marts.mart_abc_xyz WHERE loja_id = 'CA_1' GROUP BY categoria_id ORDER BY 1
```

| categoria_id | series | valor | cv_mediano |
|---|---|---|---|
| FOODS | 1437 | 2816245 | 0.631 |
| HOBBIES | 565 | 857440 | 0.787 |
| HOUSEHOLD | 1047 | 1480254 | 0.689 |

## Fronteiras das classes ABC (CA_1)

```sql
SELECT classe_abc, COUNT(*) series, ROUND(SUM(participacao_valor),4) participacao_valor,
  ROUND(MIN(participacao_acumulada - participacao_valor),4) acum_anterior_min, ROUND(MAX(participacao_acumulada - participacao_valor),4) acum_anterior_max
FROM workspace.m5_marts.mart_abc_xyz WHERE loja_id = 'CA_1' GROUP BY classe_abc ORDER BY 1
```

| classe_abc | series | participacao_valor | acum_anterior_min | acum_anterior_max |
|---|---|---|---|---|
| A | 1248 | 0.8001 | 0.0000 | 0.7999 |
| B | 932 | 0.1499 | 0.8001 | 0.9499 |
| C | 869 | 0.0500 | 0.9500 | 1.0000 |

## Distribuição dos intervalos entre vendas (CA_1)

```sql
WITH v AS (SELECT DATEDIFF(data, LAG(data) OVER (PARTITION BY serie_id ORDER BY data)) i
  FROM workspace.m5_marts.fct_vendas_diarias WHERE loja_id = 'CA_1' AND unidades > 0)
SELECT CASE WHEN i = 1 THEN '1 dia' WHEN i <= 3 THEN '2 a 3' WHEN i <= 7 THEN '4 a 7' WHEN i <= 28 THEN '8 a 28' ELSE 'mais de 28' END faixa,
  COUNT(*) intervalos, ROUND(COUNT(*) / SUM(COUNT(*)) OVER (), 4) participacao
FROM v WHERE i IS NOT NULL GROUP BY 1 ORDER BY MIN(i)
```

| faixa | intervalos | participacao |
|---|---|---|
| 1 dia | 1452518 | 0.6782 |
| 2 a 3 | 460596 | 0.2151 |
| 4 a 7 | 162207 | 0.0757 |
| 8 a 28 | 57638 | 0.0269 |
| mais de 28 | 8771 | 0.0041 |

## Resumo por classe de Syntetos-Boylan (CA_1)

```sql
SELECT classe_sb_diaria, COUNT(*) series, ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY adi_diario),2) adi_mediano,
  ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY cv2_diario),3) cv2_mediano, ROUND(AVG(pct_dias_com_venda),3) pct_dias_com_venda_medio
FROM workspace.m5_marts.mart_intermitencia WHERE loja_id = 'CA_1' GROUP BY 1 ORDER BY 2 DESC
```

| classe_sb_diaria | series | adi_mediano | cv2_mediano | pct_dias_com_venda_medio |
|---|---|---|---|---|
| intermittent | 2195 | 2.77 | 0.32 | 0.374 |
| lumpy | 543 | 2.0 | 0.609 | 0.483 |
| smooth | 234 | 1.17 | 0.365 | 0.864 |
| erratic | 77 | 1.21 | 0.605 | 0.834 |

## Classe diária × classe semanal (M5 inteiro)

```sql
SELECT classe_sb_diaria, COUNT_IF(classe_sb_semanal='smooth') smooth, COUNT_IF(classe_sb_semanal='erratic') erratic,
  COUNT_IF(classe_sb_semanal='intermittent') intermittent, COUNT_IF(classe_sb_semanal='lumpy') lumpy
FROM workspace.m5_marts.mart_intermitencia GROUP BY 1 ORDER BY 1
```

| classe_sb_diaria | smooth | erratic | intermittent | lumpy |
|---|---|---|---|---|
| erratic | 692 | 176 | 0 | 0 |
| intermittent | 11104 | 531 | 9274 | 1242 |
| lumpy | 2284 | 1262 | 797 | 1221 |
| smooth | 1906 | 1 | 0 | 0 |

## Séries lançadas depois do início do M5

```sql
SELECT COUNT(*) series, ROUND(AVG(DATEDIFF(data_primeira_venda, DATE'2011-01-29')),0) dias_ate_primeira_venda_medio,
  COUNT_IF(data_primeira_venda > DATE'2011-01-29') series_lancadas_depois_do_inicio
FROM workspace.m5_intermediate.int_m5__primeira_venda
```

| series | dias_ate_primeira_venda_medio | series_lancadas_depois_do_inicio |
|---|---|---|
| 30490 | 406.0 | 23511 |

## Funil do filtro de mudança de preço

```sql
WITH s AS (SELECT serie_id, semana_walmart, dias_na_semana, preco_medio,
  LAG(preco_medio) OVER (PARTITION BY serie_id ORDER BY semana_walmart) ant,
  COUNT(*) OVER (PARTITION BY serie_id ORDER BY semana_walmart ROWS BETWEEN 4 PRECEDING AND 1 PRECEDING) sa,
  COUNT(*) OVER (PARTITION BY serie_id ORDER BY semana_walmart ROWS BETWEEN CURRENT ROW AND 3 FOLLOWING) sd,
  MIN(dias_na_semana) OVER (PARTITION BY serie_id ORDER BY semana_walmart ROWS BETWEEN CURRENT ROW AND 3 FOLLOWING) md
  FROM workspace.m5_intermediate.int_m5__vendas_semanais)
SELECT COUNT(*) semanas, COUNT_IF(ant IS NOT NULL AND preco_medio IS NOT NULL) com_preco_anterior,
  COUNT_IF(ant <> preco_medio) qualquer_mudanca, COUNT_IF(ABS(preco_medio-ant)/ant >= 0.05) mudanca_5pct,
  COUNT_IF(ABS(preco_medio-ant)/ant >= 0.05 AND sa = 4 AND sd = 4 AND md = 7) com_janelas_cheias FROM s
```

| semanas | com_preco_anterior | qualquer_mudanca | mudanca_5pct | com_janelas_cheias |
|---|---|---|---|---|
| 6716736 | 6686246 | 78035 | 57139 | 55180 |

## Mudanças de preço por categoria e direção

```sql
SELECT categoria_id, direcao_preco, COUNT(*) mudancas, ROUND(AVG(media_unidades_antes),2) media_antes, ROUND(AVG(media_unidades_depois),2) media_depois,
  ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY variacao_preco_pct),4) var_preco_mediana, COUNT_IF(elasticidade_arco > 0) elasticidade_positiva
FROM workspace.m5_marts.mart_preco_volume GROUP BY 1,2 ORDER BY 1,2
```

| categoria_id | direcao_preco | mudancas | media_antes | media_depois | var_preco_mediana | elasticidade_positiva |
|---|---|---|---|---|---|---|
| FOODS | aumento | 21043 | 16.36 | 17.98 | 0.1299 | 10991 |
| FOODS | reducao | 16146 | 13.28 | 16.58 | -0.1431 | 5462 |
| HOBBIES | aumento | 3456 | 8.13 | 8.13 | 0.1146 | 1879 |
| HOBBIES | reducao | 2530 | 4.04 | 7.04 | -0.1228 | 674 |
| HOUSEHOLD | aumento | 6730 | 5.88 | 6.77 | 0.134 | 3771 |
| HOUSEHOLD | reducao | 5275 | 4.38 | 5.42 | -0.1425 | 1712 |

## Sequências de 7+ dias sem venda (ver também 11-sequencias-sem-venda.sql)

```sql
WITH giro AS (SELECT serie_id FROM workspace.m5_marts.fct_vendas_diarias WHERE NOT antes_lancamento GROUP BY serie_id HAVING AVG(unidades) >= 5),
z AS (SELECT f.serie_id, f.data, DATE_SUB(f.data, CAST(ROW_NUMBER() OVER (PARTITION BY f.serie_id ORDER BY f.data) AS INT)) ilha
  FROM workspace.m5_marts.fct_vendas_diarias f JOIN giro g ON f.serie_id = g.serie_id WHERE NOT f.antes_lancamento AND f.unidades = 0),
s AS (SELECT serie_id, ilha, COUNT(*) dias FROM z GROUP BY serie_id, ilha HAVING COUNT(*) >= 7)
SELECT (SELECT COUNT(*) FROM giro) AS series_giro_alto, COUNT(DISTINCT serie_id) AS series_com_sequencia, COUNT(*) AS sequencias, SUM(dias) AS dias_zerados FROM s
```

| series_giro_alto | series_com_sequencia | sequencias | dias_zerados |
|---|---|---|---|
| 1438 | 1254 | 8916 | 261081 |


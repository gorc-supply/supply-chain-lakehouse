# `mart_abc_xyz` e `mart_abc_xyz_matriz` — valor, previsibilidade e a matriz com PIVOT

**Pergunta de negócio:** quais séries concentram valor (ABC) e quais são previsíveis (XYZ)? No almoxarifado e no
planejamento, a combinação decide esforço e política: AX é cara e fácil de prever; AZ é cara e difícil, e é onde o
erro de forecast mais dói.

**Grão:** série (item × loja); a matriz é loja × classe ABC. **Código:**
[`mart_abc_xyz.sql`](../../dbt/models/marts/mart_abc_xyz.sql), [`mart_abc_xyz_matriz.sql`](../../dbt/models/marts/mart_abc_xyz_matriz.sql),
macros em [`metricas_supply_chain.sql`](../../dbt/macros/metricas_supply_chain.sql). Amostras reais, loja `CA_1`.

## CTE por CTE

### 1. `semanas_completas_ordenadas` e `janela` — "as últimas 52 semanas"

```sql
SELECT semana_walmart, DENSE_RANK() OVER (ORDER BY semana_walmart DESC) AS semanas_atras
FROM int_m5__vendas_semanais WHERE dias_na_semana = 7 GROUP BY semana_walmart
```

| semana_walmart | semanas_atras |
|---|---|
| 11616 | 1 |
| 11615 | 2 |
| 11614 | 3 |

`janela` fica com `semanas_atras <= 52`. Como `semana_walmart` não é contínua (11552 → 11601), "últimas 52" sai de
um ranking, não de `MAX(semana) - 52`. E só semanas completas entram, para a semana parcial do fim do arquivo não
puxar a média para baixo.

### 2. `semanas_na_janela` — `INNER JOIN` com a janela

| serie_id | semana_walmart | unidades | receita |
|---|---|---|---|
| HOUSEHOLD_1_452_CA_1 | 11517 | 5 | 14.85 |
| HOUSEHOLD_2_057_CA_1 | 11517 | 0 | 0.00 |

As semanas com zero ficam: elas são parte da variabilidade que o XYZ mede.

### 3. `valor_e_variabilidade_por_serie` — valor e CV

`valor_janela = SUM(receita)` e `cv_semanal = {{ coef_variacao('unidades') }}` (vira
`STDDEV_POP(unidades) / NULLIF(AVG(unidades), 0)`).

| serie_id | semanas_na_janela | valor_janela | cv_semanal |
|---|---|---|---|
| HOUSEHOLD_1_110_CA_1 | 52 | 14781.52 | 0.2704 |
| FOODS_3_787_CA_1 | 52 | 1510.32 | 0.4740 |
| HOUSEHOLD_1_444_CA_1 | 52 | 800.32 | 0.8557 |

### 4. `participacao_acumulada` — Pareto com window

```sql
valor_janela / SUM(valor_janela) OVER (PARTITION BY loja_id)                                   AS participacao_valor,
SUM(valor_janela) OVER (PARTITION BY loja_id ORDER BY valor_janela DESC, serie_id ASC
                        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
  / SUM(valor_janela) OVER (PARTITION BY loja_id)                                              AS participacao_acumulada,
ROW_NUMBER() OVER (PARTITION BY loja_id ORDER BY valor_janela DESC, serie_id ASC)               AS posicao_valor_loja
```

| serie_id | valor_janela | participacao_valor | participacao_acumulada | posicao_valor_loja |
|---|---|---|---|---|
| FOODS_3_120_CA_1 | 73519.74 | 0.01426 | 0.01426 | 1 |
| HOBBIES_1_354_CA_1 | 55060.08 | 0.01068 | 0.02495 | 2 |
| FOODS_3_511_CA_1 | 37923.16 | 0.00736 | 0.03231 | 3 |

### 5. `classificado` e o `SELECT` final

`participacao_acumulada_anterior = participacao_acumulada - participacao_valor` e as macros:
`classe_abc('participacao_acumulada_anterior')` (A < 0,80; B < 0,95) e `classe_xyz('cv_semanal')` (X ≤ 0,5; Y ≤ 1,0).
`NTILE(10)` dá o decil de valor dentro da loja.

## A matriz com `PIVOT`

```sql
SELECT * FROM series
PIVOT (
    COUNT(serie_id) AS series,
    SUM(participacao_valor) AS participacao_valor
    FOR classe_xyz IN ('X' AS x, 'Y' AS y, 'Z' AS z)
)
```

Resultado real da loja `CA_1`:

| classe_abc | x_series | x_participacao_valor | y_series | y_participacao_valor | z_series | z_participacao_valor |
|---|---:|---:|---:|---:|---:|---:|
| A | 677 | 0.5133 | 500 | 0.2532 | 71 | 0.0337 |
| B | 174 | 0.0304 | 619 | 0.0981 | 139 | 0.0214 |
| C | 15 | 0.0012 | 350 | 0.0253 | 504 | 0.0234 |

Na CA_1, 677 séries AX carregam 51% do valor da loja; as 504 CZ somam 2%.

## Por que foi escrita assim

- **Participação acumulada até a série anterior.** Com o acumulado "até a própria série", a série que cruza 80%
  cairia em B mesmo tendo puxado o acumulado de 79% para 81%. Usar o anterior deixa a fronteira estável e garante que a
  primeira série é sempre A. É uma convenção, e está escrita em [metricas.md](../metricas.md).
- **Desempate determinístico** (`serie_id ASC`) no `ORDER BY` da window: duas séries com o mesmo valor teriam
  `ROW_NUMBER` e acumulado diferentes a cada execução sem isso, e a classe poderia trocar sozinha.
- **`PIVOT` contra `SUM(CASE WHEN ...)`.** A alternativa portátil é
  `COUNT(CASE WHEN classe_xyz = 'X' THEN 1 END) AS x_series` repetida seis vezes. O `PIVOT` do Databricks faz as duas
  medidas numa cláusula e gera os nomes `x_series`, `x_participacao_valor` sozinho. O custo é a portabilidade (o
  `PIVOT` não existe em todo banco). Para o Power BI, o visual de matriz pivota sozinho; o mart com `PIVOT` existe para
  quem consulta em SQL ou exporta para Excel.
- **ABC dentro da loja**, não da rede inteira: é a loja (ou o CD que a abastece) que decide política de estoque.

## Cuidado de performance

Três windows com a mesma partição (`loja_id`) e a mesma ordenação viram um único sort; a janela de 52 semanas é
resolvida por `INNER JOIN` com uma tabela de 52 linhas, candidata natural a *broadcast join* (a tabela pequena vai
para todos os executores e a grande não precisa de shuffle; não abri o profile deste mart para confirmar). O que poderia doer é o `SUM() OVER
(PARTITION BY loja_id)` sem `ORDER BY`, que precisa da partição inteira na memória: com ~3 mil séries por loja, é
nada.

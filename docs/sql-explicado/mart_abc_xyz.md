# `mart_abc_xyz` e `mart_abc_xyz_matriz` — valor, previsibilidade e a matriz com PIVOT

**Pergunta de negócio:** quais séries concentram valor (ABC) e quais são previsíveis (XYZ)? No almoxarifado e no
planejamento, a combinação decide esforço e política: AX é cara e fácil de prever; AZ é cara e difícil, e é onde o
erro de forecast mais dói.

**Grão:** série (item × loja); a matriz é loja × classe ABC. **Código:**
[`mart_abc_xyz.sql`](../../dbt/models/marts/mart_abc_xyz.sql), [`mart_abc_xyz_matriz.sql`](../../dbt/models/marts/mart_abc_xyz_matriz.sql),
macros em [`metricas_supply_chain.sql`](../../dbt/macros/metricas_supply_chain.sql). Amostras reais da loja `CA_1`, sempre
**agregadas** (por categoria, decil ou classe): as regras do M5 não permitem republicar os dados linha a linha.

As consultas que geraram cada tabela agregada estão em
[12-agregados-sql-explicado.md](../resultados/12-agregados-sql-explicado.md).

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

Na CA_1, o join deixa 158.328 linhas: 3.049 séries × 52 semanas (todas as séries da loja já estavam lançadas um ano
antes do fim). Dessas, 30.534 semanas (19%) têm zero unidades. Elas ficam: são parte da variabilidade que o XYZ mede.

### 3. `valor_e_variabilidade_por_serie` — valor e CV

`valor_janela = SUM(receita)` e `cv_semanal = {{ coef_variacao('unidades') }}` (vira
`STDDEV_POP(unidades) / NULLIF(AVG(unidades), 0)`). Resumo por categoria na CA_1:

| categoria_id | séries | valor nas 52 semanas (US$) | CV semanal mediano |
|---|---:|---:|---:|
| FOODS | 1437 | 2.816.245 | 0,631 |
| HOBBIES | 565 | 857.440 | 0,787 |
| HOUSEHOLD | 1047 | 1.480.254 | 0,689 |

### 4. `participacao_acumulada` — Pareto com window

```sql
valor_janela / SUM(valor_janela) OVER (PARTITION BY loja_id)                                   AS participacao_valor,
SUM(valor_janela) OVER (PARTITION BY loja_id ORDER BY valor_janela DESC, serie_id ASC
                        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
  / SUM(valor_janela) OVER (PARTITION BY loja_id)                                              AS participacao_acumulada,
ROW_NUMBER() OVER (PARTITION BY loja_id ORDER BY valor_janela DESC, serie_id ASC)               AS posicao_valor_loja
```

O resultado agregado por decil de valor (`NTILE(10)`, também calculado no mart) mostra a curva de Pareto da CA_1:

| decil | séries | fatia do valor | acumulada no fim do decil | classes no decil |
|---:|---:|---:|---:|---|
| 1 | 305 | 43,9% | 43,9% | A |
| 2 | 305 | 16,1% | 60,0% | A |
| 3 | 305 | 11,2% | 71,1% | A |
| 4 | 305 | 8,2% | 79,4% | A |
| 5 | 305 | 6,3% | 85,7% | A e B |
| 6 | 305 | 5,0% | 90,7% | B |
| 7 | 305 | 3,8% | 94,5% | B |
| 8 | 305 | 2,8% | 97,4% | B e C |
| 9 | 305 | 1,9% | 99,2% | C |
| 10 | 304 | 0,8% | 100,0% | C |

Os 10% de séries mais valiosas fazem 43,9% do valor da loja.

### 5. `classificado` e o `SELECT` final

`participacao_acumulada_anterior = participacao_acumulada - participacao_valor` e as macros:
`classe_abc('participacao_acumulada_anterior')` (A < 0,80; B < 0,95) e `classe_xyz('cv_semanal')` (X ≤ 0,5; Y ≤ 1,0).

| classe_abc | séries | fatia do valor | acumulada anterior: mínima | máxima |
|---|---:|---:|---:|---:|
| A | 1248 | 80,0% | 0,0000 | 0,7999 |
| B | 932 | 15,0% | 0,8001 | 0,9499 |
| C | 869 | 5,0% | 0,9500 | 1,0000 |

As fronteiras caem exatamente nos limites (0,80 e 0,95), e a primeira série da loja tem acumulado anterior zero, como a
regra promete. É o que o teste singular `assert_abc_acumulado_fecha_em_100` confere em toda loja a cada build.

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

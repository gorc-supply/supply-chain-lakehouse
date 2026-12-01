# `mart_intermitencia` — Syntetos-Boylan nos grãos diário e semanal

**Pergunta de negócio:** que padrão de demanda cada série tem? É a pergunta que vem antes de escolher o método de
forecast: média móvel e suavização exponencial funcionam em série *smooth*; em série *intermittent* ou *lumpy* elas
erram sistematicamente, e o caminho é Croston/SBA/TSB ou agregar no tempo.

**Grão:** série. **Código:** [`mart_intermitencia.sql`](../../dbt/models/marts/mart_intermitencia.sql), macros
`coef_variacao()` e `classe_syntetos_boylan()`. Amostras reais da série `HOBBIES_1_001_CA_1`.

## CTE por CTE

### 1. `diario` — o fato a partir da primeira venda

`WHERE NOT antes_lancamento`. Esse filtro é a razão de existir o `int_m5__primeira_venda`: esta série começou a
vender em 18/07/2013; os ~900 zeros anteriores não são "demanda zero", são "item fora da loja". Deixá-los entraria no
ADI como intervalos enormes.

### 2. `dias_com_venda` — o intervalo com `LAG`

```sql
SELECT serie_id, unidades,
       DATEDIFF(data, LAG(data) OVER (PARTITION BY serie_id ORDER BY data)) AS intervalo_dias
FROM diario WHERE unidades > 0
```

| serie_id | unidades | intervalo_dias |
|---|---|---|
| HOBBIES_1_001_CA_1 | 1 | (nulo: primeira venda) |
| HOBBIES_1_001_CA_1 | 2 | 15 |
| HOBBIES_1_001_CA_1 | 1 | 2 |
| HOBBIES_1_001_CA_1 | 1 | 1 |

O detalhe que importa: o `WHERE unidades > 0` roda **antes** da window, então o `LAG` enxerga só as linhas com venda
e devolve a data da venda anterior, não a do dia anterior. (Amostra de 4 linhas da CTE, sem ordem garantida.)

### 3. `metricas_diarias`

`ADI = AVG(intervalo_dias)`, `CV² = POWER(STDDEV_POP(unidades) / NULLIF(AVG(unidades), 0), 2)` só sobre os dias com venda.

| serie_id | dias_com_venda | adi_diario | cv2_diario | media_unidades_nao_nulas |
|---|---|---|---|---|
| HOBBIES_1_001_CA_1 | 436 | 2.389 | 0.283 | 1.452 |

### 4. `periodo_por_serie`

| serie_id | data_primeira_venda | dias_desde_primeira_venda |
|---|---|---|
| HOBBIES_1_001_CA_1 | 2013-07-18 | 1040 |

### 5. `indice_semanas` e `semanas_com_venda` — o mesmo cálculo no grão semanal

Como `semana_walmart` não é contínua, o intervalo em semanas sai de um índice sequencial:
`DENSE_RANK() OVER (ORDER BY semana_walmart)`.

| semana_walmart | indice_semana |
|---|---|
| 11101 | 1 |
| 11102 | 2 |

| serie_id | unidades | intervalo_semanas |
|---|---|---|
| HOBBIES_1_001_CA_1 | 1 | (nulo) |
| HOBBIES_1_001_CA_1 | 2 | 2 |
| HOBBIES_1_001_CA_1 | 6 | 1 |

### 6. `metricas_semanais`, `juntas`, `classificadas`

| serie_id | adi_diario | cv2_diario | classe_sb_diaria | adi_semanal | cv2_semanal | classe_sb_semanal |
|---|---|---|---|---|---|---|
| HOBBIES_1_001_CA_1 | 2.389 | 0.283 | intermittent | 1.042 | 0.256 | smooth |

A mesma série é **intermittent no grão diário** (vende, em média, a cada 2,4 dias) e **smooth no semanal** (vende em
quase toda semana, com tamanho estável). Não é contradição: é o argumento da agregação temporal. Se o plano de
reposição é semanal, prever a semana é mais fácil do que prever o dia.

No M5 inteiro isso aparece em escala ([05-intermitencia.csv](../resultados/05-intermitencia.csv)): no grão diário
72,7% das séries são *intermittent* e 18,2% *lumpy*; no semanal, 52,4% viram *smooth*.

## Por que foi escrita assim

- **`LAG` contra self-join** para achar a venda anterior: o self-join precisaria de
  `MAX(b.data) WHERE b.data < a.data`, uma junção por desigualdade que cresce de forma quadrática por série. O `LAG`
  resolve numa passada ordenada.
- **ADI como média dos intervalos**, e não "dias totais / dias com venda". As duas definições aparecem na literatura e
  dão números parecidos; a dos intervalos é a que o PROMPT pedia e a que deixa o `LAG` à vista. Série com uma venda
  só não tem intervalo e vira `sem_historico` (nenhuma no recorte atual).
- **Os dois grãos na mesma tabela**, com a var `intermitencia_grao` escolhendo qual vai para `classe_sb`. Comparar os
  grãos é a parte mais útil do mart; calcular duas vezes em modelos separados duplicaria a leitura do fato.
- **`QUALIFY`?** Não coube aqui: não há filtro sobre resultado de window. Ele aparece nos exercícios de deduplicação do `estudo/`.

## Cuidado de performance

É o único mart que lê o fato diário inteiro (59 milhões de linhas) e faz uma window por série sobre ele. O filtro
`unidades > 0` antes da window reduz o que precisa ser ordenado para 18.939.271 linhas (os dias com venda, 32% do
fato), e a
partição é por `serie_id`, que distribui bem (30 mil chaves). Levou 9,6 s no build dos 3 estados.

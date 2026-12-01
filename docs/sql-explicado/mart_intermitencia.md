# `mart_intermitencia` — Syntetos-Boylan nos grãos diário e semanal

**Pergunta de negócio:** que padrão de demanda cada série tem? É a pergunta que vem antes de escolher o método de
forecast: média móvel e suavização exponencial funcionam em série *smooth*; em série *intermittent* ou *lumpy* elas
erram sistematicamente, e o caminho é Croston/SBA/TSB ou agregar no tempo.

**Grão:** série. **Código:** [`mart_intermitencia.sql`](../../dbt/models/marts/mart_intermitencia.sql), macros
`coef_variacao()` e `classe_syntetos_boylan()`. Amostras reais e **agregadas** (loja CA_1 ou M5 inteiro): as regras do
M5 não permitem republicar os dados linha a linha.

As consultas que geraram cada tabela agregada estão em
[12-agregados-sql-explicado.md](../resultados/12-agregados-sql-explicado.md).

## CTE por CTE

### 1. `diario` — o fato a partir da primeira venda

`WHERE NOT antes_lancamento`. Esse filtro é a razão de existir o `int_m5__primeira_venda`: 23.511 das 30.490 séries
só começam a vender depois do primeiro dia do M5, em média 406 dias depois. Esses zeros iniciais não são "demanda
zero", são "item fora da loja"; se ficassem, entrariam no ADI como intervalos enormes.

### 2. `dias_com_venda` — o intervalo com `LAG`

```sql
SELECT serie_id, unidades,
       DATEDIFF(data, LAG(data) OVER (PARTITION BY serie_id ORDER BY data)) AS intervalo_dias
FROM diario WHERE unidades > 0
```

O detalhe que importa: o `WHERE unidades > 0` roda **antes** da window, então o `LAG` enxerga só as linhas com venda e
devolve a data da venda anterior, não a do dia anterior. Distribuição dos intervalos na loja CA_1:

| intervalo até a venda anterior | intervalos | fatia |
|---|---:|---:|
| 1 dia | 1.452.518 | 67,8% |
| 2 a 3 dias | 460.596 | 21,5% |
| 4 a 7 dias | 162.207 | 7,6% |
| 8 a 28 dias | 57.638 | 2,7% |
| mais de 28 dias | 8.771 | 0,4% |

### 3. `metricas_diarias` e `periodo_por_serie`

`ADI = AVG(intervalo_dias)`, `CV² = POWER(STDDEV_POP(unidades) / NULLIF(AVG(unidades), 0), 2)` só sobre os dias com
venda, e o período desde a primeira venda. Resumo por classe na CA_1:

| classe (grão diário) | séries | ADI mediano | CV² mediano | fatia média dos dias com venda |
|---|---:|---:|---:|---:|
| intermittent | 2195 | 2,77 | 0,320 | 37,4% |
| lumpy | 543 | 2,00 | 0,609 | 48,3% |
| smooth | 234 | 1,17 | 0,365 | 86,4% |
| erratic | 77 | 1,21 | 0,605 | 83,4% |

### 4. `indice_semanas` e `semanas_com_venda` — o mesmo cálculo no grão semanal

Como `semana_walmart` não é contínua (11152 → 11201), o intervalo em semanas sai de um índice sequencial,
`DENSE_RANK() OVER (ORDER BY semana_walmart)`, calculado sobre as semanas distintas do calendário. O resto é a mesma
lógica do grão diário: `LAG` do índice sobre as semanas com venda.

### 5. `metricas_semanais`, `juntas`, `classificadas`

O cruzamento das duas classificações no M5 inteiro (linhas: classe diária; colunas: classe semanal):

| classe diária ↓ / semanal → | smooth | erratic | intermittent | lumpy |
|---|---:|---:|---:|---:|
| smooth | 1.906 | 1 | 0 | 0 |
| erratic | 692 | 176 | 0 | 0 |
| intermittent | 11.104 | 531 | 9.274 | 1.242 |
| lumpy | 2.284 | 1.262 | 797 | 1.221 |

Metade das séries intermitentes no dia (11.104 de 22.151) vira *smooth* na semana. Não é contradição: é o argumento da
agregação temporal. Se o plano de reposição é semanal, prever a semana é mais fácil do que prever o dia. No total
([05-intermitencia.csv](../resultados/05-intermitencia.csv)): no grão diário 72,7% das séries são *intermittent* e 18,2%
*lumpy*; no semanal, 52,4% são *smooth*. E nenhuma série *smooth* no dia piora para intermitente na semana, como era de
esperar.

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

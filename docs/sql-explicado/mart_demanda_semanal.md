# `mart_demanda_semanal` — demanda semanal com médias móveis, LAG, acumulado e ranking

**Pergunta de negócio:** como a demanda de cada item, loja e categoria evolui semana a semana? É o mart que um
planejador abre para ver tendência (médias móveis), ruído (variação contra a semana anterior), quanto já vendeu no
ano e onde a série está dentro da categoria.

**Grão:** série (item × loja) × semana Walmart, desde a primeira venda. **Código:**
[`dbt/models/marts/mart_demanda_semanal.sql`](../../dbt/models/marts/mart_demanda_semanal.sql). Entrada:
`int_m5__vendas_semanais` (6.716.752 linhas no recorte dos 3 estados).

As amostras abaixo são reais: cada CTE rodada isoladamente com `tools/amostras_ctes.py`, filtrada na série
`FOODS_3_090_CA_1` (um item de alimentos da loja CA_1) entre o fim de 2015 e o começo de 2016.

## CTE por CTE

### 1. `semanas` — import

`SELECT * FROM int_m5__vendas_semanais`. Nada de lógica: a CTE de import deixa explícito de onde vem cada coisa.

| serie_id | semana_walmart | data_inicio_semana | dias_na_semana | unidades |
|---|---|---|---|---|
| FOODS_3_090_CA_1 | 11549 | 2016-01-02 | 7 | 117 |
| FOODS_3_090_CA_1 | 11550 | 2016-01-09 | 7 | 371 |
| FOODS_3_090_CA_1 | 11551 | 2016-01-16 | 7 | 345 |
| FOODS_3_090_CA_1 | 11552 | 2016-01-23 | 7 | 314 |
| FOODS_3_090_CA_1 | 11601 | 2016-01-30 | 7 | 332 |

Repare que `semana_walmart` pula de 11552 para 11601: é ano + semana, **não é contínua**. Qualquer conta do tipo
`semana - 1` quebra na virada do ano; por isso o projeto ordena por ela, mas nunca subtrai.

### 2. `semanas_com_ano` — coluna de apoio

Acrescenta `ano_semana` (ano do sábado que abre a semana, para o acumulado reiniciar) e `semana_completa`
(`dias_na_semana = 7`, falso na última semana do arquivo `validation` e na semana do lançamento).

### 3. `medias_moveis` — as windows por série

```sql
AVG(unidades) OVER (PARTITION BY serie_id ORDER BY semana_walmart ROWS BETWEEN 3 PRECEDING AND CURRENT ROW)  -- média 4s
AVG(unidades) OVER (PARTITION BY serie_id ORDER BY semana_walmart ROWS BETWEEN 12 PRECEDING AND CURRENT ROW) -- média 13s
LAG(unidades) OVER (PARTITION BY serie_id ORDER BY semana_walmart)                                          -- semana anterior
SUM(unidades) OVER (PARTITION BY serie_id, ano_semana ORDER BY semana_walmart ROWS UNBOUNDED PRECEDING)     -- acumulado no ano
COUNT(*)      OVER (... ROWS BETWEEN 12 PRECEDING AND CURRENT ROW)                                           -- quantas semanas a janela de 13 tem
```

| semana_walmart | unidades | media_movel_4s | media_movel_13s | unidades_semana_anterior | unidades_acumuladas_ano | semanas_na_janela_13s |
|---|---|---|---|---|---|---|
| 11549 | 117 | 29.25 | 270.85 | 0 | 117 | 13 |
| 11550 | 371 | 122.0 | 273.08 | 117 | 488 | 13 |
| 11551 | 345 | 208.25 | 266.0 | 371 | 833 | 13 |
| 11552 | 314 | 286.75 | 255.46 | 345 | 1147 | 13 |
| 11601 | 332 | 340.5 | 247.38 | 314 | 1479 | 13 |

A amostra conta uma história que o M5 não consegue confirmar: a média de 4 semanas de 02/01/2016 é 117 / 4 = 29,25,
ou seja, as **três semanas anteriores tiveram zero** unidades, num item que vende ~300 por semana. Para um planejador isso tem
cara de ruptura (produto faltando na gôndola), não de queda de demanda. O dataset não tem estoque para provar; é
exatamente o caso de **demanda censurada** que entra nas limitações do README. E é por isso que a média de 13
semanas existe: ela amortece esse buraco (270 contra 29).

### 4. `ranking_na_categoria`

```sql
DENSE_RANK() OVER (PARTITION BY loja_id, categoria_id, semana_walmart ORDER BY unidades DESC)
```

| semana_walmart | unidades | ranking_unidades_categoria_loja |
|---|---|---|
| 11549 | 117 | 15 |
| 11550 | 371 | 1 |
| 11551 | 345 | 1 |

O item é o número 1 de FOODS na CA_1 em quase todas as semanas; na semana da provável ruptura caiu para 15º.

### 5. `SELECT` final

Arredonda as médias para `DECIMAL(12,2)`, calcula `variacao_pct = (unidades - LAG) / NULLIF(LAG, 0)` e **anula a média
de 13 semanas enquanto a janela não tem 13 semanas** (`CASE WHEN semanas_na_janela_13s = 13`). Sem isso, a média de
13 da 2ª semana de vida do item seria a média de 2 semanas, com o mesmo nome.

## Por que foi escrita assim

- **Window, não self-join.** A alternativa clássica para média móvel é juntar a tabela com ela mesma
  (`ON b.semana BETWEEN a.semana - 3 AND a.semana`). Além de explodir o número de linhas antes de agregar, ela
  depende de subtrair semanas, que aqui não são contínuas. A window com `ROWS` usa a posição, não o valor.
- **`ROWS`, não `RANGE`.** Com `ORDER BY` e sem frame explícito, o padrão é `RANGE BETWEEN UNBOUNDED PRECEDING AND
  CURRENT ROW`, que trata empates como uma coisa só. Aqui não há empate na ordenação (uma linha por série e semana),
  mas o frame explícito deixa a intenção clara e evita surpresa se o grão mudar.
- **`DENSE_RANK`, não `RANK` nem `ROW_NUMBER`.** Dois itens empatados em unidades dividem a posição e o próximo não
  "pula" número; para ranking de vendas é o que o comercial espera ler.
- **Uma CTE por família de window.** As que usam a mesma partição (`serie_id`) ficam juntas, o ranking (partição
  diferente) fica separado. Isso deixa o plano de execução previsível (próxima seção).

## Cuidado de performance: o que o Query Profile mostrou

![Query Profile do mart_demanda_semanal](../../images/08-query-profile.png)

Execução do build final (3 estados): **7,8 s de relógio**, 6.716.752 linhas lidas (57 MB, 4 arquivos, 0% podado) e
6.716.736 escritas. Os operadores, pelo tempo somado das tarefas:

| Operador | Fatia do tempo | O que é |
|---|---:|---|
| Sort (3) | 35,6% | um sort para cada grupo de window |
| Shuffle (2) | 31,7% | redistribuição dos dados por chave de partição |
| Write Into (1) | 21,0% | gravação da tabela Delta |
| Window (3) | 8,8% | o cálculo das windows em si |
| Scan (1) | 2,9% | leitura |

O plano tem **dois shuffles**: um por `serie_id` (médias, LAG, acumulado) e outro por `loja_id, categoria_id,
semana_walmart` (ranking). O acumulado no ano particiona por `(serie_id, ano_semana)`, mas **não gerou shuffle
novo**, só um sort: os dados já estavam distribuídos por `serie_id`, e isso satisfaz uma partição que começa por
`serie_id`. Foi a confirmação prática do motivo de agrupar as windows por partição.

**O que eu mudei:** nada no SQL, e explico por quê. O segundo shuffle é o preço do ranking por categoria, que é parte
da pergunta de negócio; tirar o ranking daqui só o mudaria de lugar. O custo total (7,8 s num 2X-Small, sem *spill*
para disco) é pequeno perto do build inteiro (~3 min, dominado pela latência fixa de ~100 testes). O que eu testaria
se o volume crescer 10×: materializar o ranking num modelo separado e incremental por semana, porque o ranking de
uma semana fechada nunca muda.

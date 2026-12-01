# `mart_demanda_semanal` — demanda semanal com médias móveis, LAG, acumulado e ranking

**Pergunta de negócio:** como a demanda de cada item, loja e categoria evolui semana a semana? É o mart que um
planejador abre para ver tendência (médias móveis), ruído (variação contra a semana anterior), quanto já vendeu no
ano e onde a série está dentro da categoria.

**Grão:** série (item × loja) × semana Walmart, desde a primeira venda. **Código:**
[`dbt/models/marts/mart_demanda_semanal.sql`](../../dbt/models/marts/mart_demanda_semanal.sql). Entrada:
`int_m5__vendas_semanais` (6.716.752 linhas no recorte dos 3 estados).

As amostras abaixo são reais, mas **agregadas**: as regras do M5 não permitem republicar os dados, então em vez de uma
série individual mostro a mesma lógica aplicada ao total de FOODS na loja CA_1 (~1.436 séries somadas) entre o fim de
2015 e o começo de 2016. As windows são idênticas às do mart; só a partição muda de `serie_id` para loja × categoria.

As consultas que geraram cada tabela agregada estão em
[12-agregados-sql-explicado.md](../resultados/12-agregados-sql-explicado.md).

## CTE por CTE

### 1. `semanas` — import

`SELECT * FROM int_m5__vendas_semanais`. Nada de lógica: a CTE de import deixa explícito de onde vem cada coisa.

| semana_walmart | data_inicio_semana | séries somadas | unidades |
|---|---|---:|---:|
| 11549 | 2016-01-02 | 1435 | 18807 |
| 11550 | 2016-01-09 | 1435 | 19655 |
| 11551 | 2016-01-16 | 1436 | 18923 |
| 11552 | 2016-01-23 | 1436 | 18030 |
| 11601 | 2016-01-30 | 1436 | 20494 |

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

Mesmas windows sobre o total de FOODS na CA_1:

| semana_walmart | unidades | media_movel_4s | media_movel_13s | unidades_semana_anterior | unidades_acumuladas_ano |
|---|---:|---:|---:|---:|---:|
| 11549 | 18807 | 17805.3 | 18444.9 | 16635 | 18807 |
| 11550 | 19655 | 18171.3 | 18322.7 | 18807 | 38462 |
| 11551 | 18923 | 18505.0 | 18274.6 | 19655 | 57385 |
| 11552 | 18030 | 18853.8 | 18181.5 | 18923 | 75415 |
| 11601 | 20494 | 19275.5 | 18310.6 | 18030 | 95909 |

O acumulado reinicia na semana 11549, a primeira cujo sábado é de 2016, e a média de 13 semanas anda mais devagar que a
de 4, que é o que se espera dela.

**Por que existe a média de 13 semanas: demanda censurada.** No total de uma categoria os zeros somem, mas na série
individual eles são comuns, e nem todo zero é falta de demanda. Contando no fato inteiro: das 1.438 séries de giro alto
(média de 5 unidades ou mais por dia depois do lançamento), **1.254 tiveram pelo menos uma sequência de 7 ou mais dias
seguidos com zero**, somando 8.916 sequências e 261.081 dias zerados
([11-sequencias-sem-venda](../resultados/11-sequencias-sem-venda.csv)). Num item que vende todo dia, uma semana inteira
sem venda tem cara de ruptura (produto faltando na gôndola), e o M5 não tem estoque para confirmar. A média de 4
semanas despenca nesses buracos; a de 13 amortece.

### 4. `ranking_na_categoria`

```sql
DENSE_RANK() OVER (PARTITION BY loja_id, categoria_id, semana_walmart ORDER BY unidades DESC)
```

Na loja CA_1, semana 11601:

| categoria_id | séries na semana | maior posição (`DENSE_RANK`) |
|---|---:|---:|
| FOODS | 1436 | 104 |
| HOBBIES | 565 | 54 |
| HOUSEHOLD | 1047 | 61 |

1.436 séries, mas a maior posição é 104: `DENSE_RANK` dá a mesma posição a quem vendeu a mesma quantidade, e como a
maioria das séries vende pouco (muitas vendem zero na semana), há muitos empates. É exatamente o comportamento que se
quer num ranking de vendas; com `ROW_NUMBER`, empates virariam posições diferentes ao acaso.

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

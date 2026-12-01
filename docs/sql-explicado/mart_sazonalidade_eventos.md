# Sazonalidade, eventos e SNAP: `mart_sazonalidade_dia_semana`, `mart_uplift_eventos`, `mart_efeito_snap`

**Pergunta de negócio:** quanto o dia da semana, os eventos e o SNAP mexem na demanda? O PROMPT sugeria um mart
só; separei em três porque as três respostas têm **grãos diferentes** (estado × categoria × dia da semana; estado ×
categoria × dia com evento; estado × categoria), e juntar grãos numa tabela só obriga quem consome a saber qual
linha é de qual pergunta.

Os três leem a mesma base, [`int_m5__vendas_diarias_estado_categoria`](../../dbt/models/intermediate/int_m5__vendas_diarias_estado_categoria.sql):
total diário por estado e categoria (17.469 linhas = 3 estados × 3 categorias × 1.941 dias, em vez de 59 milhões), com calendário, SNAP do estado e a marca
`loja_fechada` (venda zero no estado inteiro, que no M5 é o Natal).

## 1. `mart_sazonalidade_dia_semana`

CTEs: `dias` (sem dias de loja fechada) → `media_por_dia_semana` (`AVG(unidades) GROUP BY dia da semana`) →
`com_media_geral` (`AVG(media) OVER (PARTITION BY estado_id, categoria_id)`, a média das 7 médias) → índice e `RANK()`.

Resultado real, Texas, HOUSEHOLD:

| dia_semana_nome | dias_observados | media_unidades_dia_semana | media_unidades_geral | indice_dia_semana | ranking |
|---|---:|---:|---:|---:|---:|
| Monday | 277 | 2189.53 | 2282.92 | 0.9591 | 4 |
| Tuesday | 277 | 1979.92 | 2282.92 | 0.8673 | 6 |
| Wednesday | 277 | 1968.42 | 2282.92 | 0.8622 | 7 |
| Thursday | 277 | 1986.61 | 2282.92 | 0.8702 | 5 |
| Friday | 277 | 2268.21 | 2282.92 | 0.9936 | 3 |
| Saturday | 278 | 2804.34 | 2282.92 | 1.2284 | 1 |
| Sunday | 278 | 2783.41 | 2282.92 | 1.2192 | 2 |

**Por que a média das médias** e não a média de todos os dias: os dias da semana não aparecem o mesmo número de
vezes (277 ou 278, e menos quando se tira o Natal). A média das médias dá peso igual a cada dia da semana, que é o que
um índice sazonal precisa para somar 7.

## 2. `mart_uplift_eventos`

```sql
AVG(CASE WHEN NOT tem_evento THEN unidades END) OVER (
    PARTITION BY estado_id, categoria_id, dia_semana_nome ORDER BY data
    ROWS BETWEEN 4 PRECEDING AND 1 PRECEDING
) AS unidades_base
```

O truque está em dois lugares. A partição por **dia da semana** faz "4 linhas anteriores" significar "as 4 quintas-feiras
anteriores", e o `CASE` dentro do `AVG` descarta as que tinham evento (o `AVG` ignora nulos). Assim a base de um feriado
não é contaminada pelo feriado de outro ano ou pelo dia da semana.

Amostra real da CTE `linha_de_base`, Califórnia, FOODS, quintas-feiras de novembro de 2015:

| data | unidades | tem_evento | evento_nome_1 | unidades_base | dias_na_base |
|---|---:|---|---|---:|---:|
| 2015-11-19 | 8130 | false | | 8815.25 | 4 |
| 2015-11-26 | 6673 | true | Thanksgiving | 8603.5 | 4 |

E no mart: Thanksgiving 2015 na CA/FOODS teve `uplift_pct = 6673 / 8603,5 - 1 = -22,4%`. O `WHERE dias_na_base >= 2`
descarta eventos sem base suficiente (os do primeiro mês do M5).

**Alternativa considerada:** self-join do dia do evento com os 4 mesmos dias da semana anteriores
(`ON b.data IN (a.data - 7, a.data - 14, ...)`). Funciona, mas pula de lado quando uma das 4 semanas tem evento (a base
fica com 3 dias e ninguém percebe). Com window, `dias_na_base` mostra quantos dias entraram.

## 3. `mart_efeito_snap`

CTEs: `dias` (sem evento e sem loja fechada) → `por_dia_semana` (média com e sem SNAP **dentro de cada dia da
semana**, com `AVG(CASE WHEN snap_ativo THEN unidades END)`) → média dos 7 efeitos.

Amostra real de `por_dia_semana`, Wisconsin, FOODS:

| dia_semana_nome | media_com_snap | media_sem_snap | dias_com_snap | dias_sem_snap |
|---|---:|---:|---:|---:|
| Monday | 7576.7 | 5724.7 | 80 | 161 |
| Wednesday | 7312.6 | 5531.0 | 87 | 169 |
| Saturday | 9531.1 | 7625.8 | 89 | 178 |
| Sunday | 9308.4 | 7175.8 | 74 | 165 |

Resultado ([07-snap.csv](../resultados/07-snap.csv)): efeito de **+30,4%** em FOODS em Wisconsin, +15,9% no Texas e
+10,3% na Califórnia; em HOBBIES e HOUSEHOLD fica entre +1% e +4%. Faz sentido: SNAP é benefício para comida.

**Por que dentro do dia da semana:** os dias de SNAP são fixos no mês e caem em dias da semana diferentes a cada mês,
mas não de forma equilibrada num período curto. Comparar "todos os dias com SNAP" contra "todos sem" misturaria o
efeito do fim de semana. **Limite que fica:** os dias de SNAP são sempre na primeira metade do mês, então o efeito
também carrega o "começo do mês" (salário). O M5 não tem como separar os dois.

## Cuidado de performance

A decisão que pesa aqui é a tabela intermediária: agregar 59 milhões de linhas para 17.469 uma vez e deixar os três
marts trabalharem em cima dela. No build final os três levaram 3,7 s, 5,4 s e 10,9 s ([log](../resultados/dbt-build-final.txt)). Ler o fato diário três
vezes custaria três scans de 59 milhões de linhas.

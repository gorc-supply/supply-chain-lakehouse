# Estudo de SQL com os dados do projeto

30 exercícios em cima das tabelas do próprio lakehouse (M5 no Databricks Free Edition), do intermediário ao
desafio. Cada um traz o contexto de supply chain, a pergunta, as tabelas, o formato do resultado (sem os valores)
e uma dica escondida. As soluções comentadas estão em [`solucoes/`](solucoes/) e só devem ser abertas depois de
tentar; todas foram executadas no warehouse ([`solucoes/_validacao.md`](solucoes/_validacao.md)).

## Como usar

1. Abra o SQL Editor do workspace (catálogo `workspace`) ou use `python tools/sql.py "<consulta>"`.
2. Faça na ordem sugerida abaixo; cada bloco usa o anterior.
3. Travou? Abra a dica. Ainda travado? Peça ajuda ao Claude no **modo tutor** (ver [CLAUDE.md](../CLAUDE.md)):
   ele dá dicas em três níveis (conceito → estrutura → trecho) e só mostra a solução se você pedir.
4. Marque em [progresso.md](progresso.md).

Cuidado com a cota da Free Edition: as consultas no fato diário (59 milhões de linhas) levam segundos, mas não
deixe nenhuma rodando em loop.

## Intermediários

| # | Exercício | Técnicas |
|---|---|---|
| 01 | [Os 10 itens que mais venderam em 2015](01-top-itens-2015.md) | Filtro por ano na data, agregação por item, ordenação e limite |
| 02 | [Participação de cada categoria na receita do ano](02-participacao-categoria-ano.md) | Dá para fazer numa consulta só: um `SUM` de agregação dentro de um `SUM() OVER (PARTITION  |
| 03 | [Venda média diária por loja, sem o Natal](03-venda-media-diaria-loja.md) | Primeiro some por loja e dia (CTE), depois tire a média |
| 04 | [Dias de evento por tipo e ano](04-dias-de-evento-por-tipo.md) | `COUNT(*) FILTER (WHERE  |
| 05 | [Preço médio por departamento em 2016](05-preco-por-departamento-2016.md) | Monte a lista de semanas de 2016 a partir do calendário (`data_inicio_semana_walmart`) e j |
| 06 | [Dias em que a loja não vendeu nada](06-dias-sem-venda-na-loja.md) | Combine todas as lojas com todos os dias (`CROSS JOIN`) e mantenha só os pares para os qua |
| 07 | [Variação contra a semana anterior por categoria](07-semana-contra-semana.md) | `LAG()` precisa ser calculado **antes** de filtrar as últimas 8 semanas, senão a primeira  |
| 08 | [Ranking das lojas por receita em cada ano](08-ranking-lojas-por-ano.md) | `RANK()` com `PARTITION BY ano` |
| 09 | [Último preço de cada item em cada loja](09-ultimo-preco-qualify.md) | `ROW_NUMBER()` ordenando a semana de forma decrescente e `QUALIFY  |
| 10 | [Unidades por categoria em colunas por ano](10-pivot-categoria-ano.md) | `PIVOT (SUM(unidades) FOR ano IN (2011 AS a2011,  |

## Avançados

| # | Exercício | Técnicas |
|---|---|---|
| 11 | [Média móvel de 7 dias de uma série](11-media-movel-7-dias.md) | Frame `ROWS BETWEEN 6 PRECEDING AND CURRENT ROW` |
| 12 | [ROWS contra RANGE quando falta dia](12-rows-contra-range.md) | Ordene por um número de dia (`DATEDIFF(data, DATE'2011-01-29')`) e use `RANGE BETWEEN 27 P |
| 13 | [Acumulado do ano e quanto do ano já foi vendido](13-acumulado-no-ano.md) | Duas windows na mesma partição: uma com `ORDER BY mes ROWS UNBOUNDED PRECEDING` (acumulado |
| 14 | [Top 3 itens por departamento em cada loja](14-top-3-por-departamento.md) | Top-N por grupo: `ROW_NUMBER() OVER (PARTITION BY loja_id, departamento_id ORDER BY unidad |
| 15 | [Maiores sequências de dias sem venda (gaps and islands)](15-gaps-and-islands-dias-sem-venda.md) | Nos dias com zero, `data - ROW_NUMBER()` (em dias) é constante dentro de uma sequência con |
| 16 | [Quartis de preço dentro de cada categoria](16-quartis-de-preco.md) | Primeiro o preço médio por item (CTE), depois `NTILE(4) OVER (PARTITION BY categoria_id OR |
| 17 | [UNPIVOT das flags de SNAP](17-unpivot-snap.md) | `UNPIVOT (snap FOR estado IN (snap_CA AS CA, snap_TX AS TX, snap_WI AS WI))` transforma as |
| 18 | [Venda nos 3 dias antes e depois de cada evento](18-antes-e-depois-do-evento.md) | Join por intervalo de datas: `ON vendas |
| 19 | [Time travel no Delta: o fato antes e depois do incremental](19-time-travel-delta.md) | `DESCRIBE HISTORY` mostra as versões e a operação de cada uma (olhe só `version`, `timesta |
| 20 | [Corrija a consulta: a receita está inflada](20-corrigir-consulta-errada.md) | Qual é o grão de cada tabela? O preço tem uma linha por semana |
| 21 | [Dias até a próxima venda com LEAD](21-dias-ate-a-proxima-venda.md) | Filtre só os dias com venda e use `LEAD(data) OVER (PARTITION BY serie_id ORDER BY data)` |
| 22 | [Mediana e percentis de preço por departamento](22-mediana-e-percentis-de-preco.md) | `PERCENTILE_CONT(0 |

## Desafios

| # | Exercício | Técnicas |
|---|---|---|
| 23 | [Refaça o ABC da CA_1 do zero e confira com o mart](23-refazer-o-abc.md) | Quatro passos: (1) as 52 últimas semanas completas com `DENSE_RANK`; (2) valor por série;  |
| 24 | [Syntetos-Boylan de três séries, na mão](24-syntetos-boylan-na-mao.md) | Intervalo: `DATEDIFF(data, LAG(data))` só nos dias com venda |
| 25 | [Uplift do Super Bowl, ano a ano](25-uplift-do-super-bowl.md) | Partição por dia da semana, `ROWS BETWEEN 4 PRECEDING AND 1 PRECEDING` e `AVG(CASE WHEN NO |
| 26 | [Prováveis rupturas em itens de giro alto](26-provaveis-rupturas.md) | Combine o exercício 15 (gaps and islands) com um filtro de giro calculado numa CTE à parte |
| 27 | [Coorte de lançamentos: como vendem as primeiras 8 semanas](27-coorte-de-lancamentos.md) | Numere as semanas de cada série a partir da primeira (`ROW_NUMBER` em `int_m5__vendas_sema |
| 28 | [Elasticidade por faixa de variação de preço](28-elasticidade-por-faixa.md) | Um `CASE` cria a faixa e outro dá a ordem; agregue com `PERCENTILE_CONT(0 |
| 29 | [Lojas que se movem juntas (correlação)](29-correlacao-entre-lojas.md) | Self-join da tabela com ela mesma por estado, categoria e semana, com `loja_a < loja_b` pa |
| 30 | [Forecast ingênuo: naive sazonal contra média móvel](30-naive-sazonal-contra-media-movel.md) | `LAG(unidades, 7)` dá o naive sazonal; `AVG(unidades) OVER ( |

## O que os 30 cobrem

Window functions com frames `ROWS` e `RANGE` (11, 12, 13), CTEs encadeadas (quase todos), gaps and islands
(15, 26), top-N por grupo (14), deduplicação com `ROW_NUMBER`/`QUALIFY` (9), `PIVOT`/`UNPIVOT` (10, 17),
joins com datas (5, 18), anti-join (6), time travel do Delta (19), corrigir uma consulta errada (20),
`LEAD`/`LAG` (7, 21), percentis (22, 28), correlação (29) e uma linha de base de forecast (30).

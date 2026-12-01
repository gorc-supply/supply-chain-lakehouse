"""Os 30 exercícios de SQL do estudo/ (enunciado + solução). Fonte única (fica dentro de estudo/solucoes/ de propósito: o SQL das soluções não sai daqui): gerar_estudo.py escreve os arquivos e
validar_estudo.py roda cada solução no warehouse.

Cada exercício: n, slug, nivel, titulo, contexto, pergunta, tabelas, formato (colunas e grão, sem valores), dica, sql.
"""

F = "workspace.m5_marts.fct_vendas_diarias"
CAL = "workspace.m5_marts.dim_calendario"
ITEM = "workspace.m5_marts.dim_item"
LOJA = "workspace.m5_marts.dim_loja"
PRECOS = "workspace.m5_staging.stg_m5__precos"
SEM = "workspace.m5_intermediate.int_m5__vendas_semanais"
EC = "workspace.m5_intermediate.int_m5__vendas_diarias_estado_categoria"
PV = "workspace.m5_intermediate.int_m5__primeira_venda"

EXERCICIOS = [
    # ------------------------------------------------------------------ intermediários (01-10)
    dict(n=1, slug="top-itens-2015", nivel="intermediário", titulo="Os 10 itens que mais venderam em 2015",
         contexto="O comercial quer saber quais itens puxaram o volume da rede em 2015, somando todas as lojas.",
         pergunta="Quais são os 10 itens com mais unidades vendidas em 2015, somando as 10 lojas?",
         tabelas=[F], formato="`item_id`, `unidades_2015`. Uma linha por item, 10 linhas, do maior para o menor.",
         dica="Filtro por ano na data, agregação por item, ordenação e limite. Nada de window ainda.",
         sql=f"""-- Agregação simples: filtra o ano, soma por item, ordena e corta em 10.
SELECT
    item_id,
    SUM(unidades) AS unidades_2015
FROM {F}
WHERE YEAR(data) = 2015
GROUP BY item_id
ORDER BY unidades_2015 DESC
LIMIT 10"""),
    dict(n=2, slug="participacao-categoria-ano", nivel="intermediário", titulo="Participação de cada categoria na receita do ano",
         contexto="No S&OP, a primeira página costuma ser 'quanto cada família representa do faturamento'.",
         pergunta="Para cada ano, qual a receita de cada categoria e que fatia ela é da receita total daquele ano?",
         tabelas=[F], formato="`ano`, `categoria_id`, `receita`, `participacao_no_ano` (0 a 1). Uma linha por ano e categoria.",
         dica="Dá para fazer numa consulta só: um `SUM` de agregação dentro de um `SUM() OVER (PARTITION BY ano)`.",
         sql=f"""-- Window sobre agregação: SUM(SUM(receita)) OVER (...) soma as receitas já agregadas do mesmo ano.
SELECT
    YEAR(data) AS ano,
    categoria_id,
    SUM(receita) AS receita,
    ROUND(SUM(receita) / SUM(SUM(receita)) OVER (PARTITION BY YEAR(data)), 4) AS participacao_no_ano
FROM {F}
GROUP BY YEAR(data), categoria_id
ORDER BY ano, receita DESC"""),
    dict(n=3, slug="venda-media-diaria-loja", nivel="intermediário", titulo="Venda média diária por loja, sem o Natal",
         contexto="Para dimensionar reposição, o planejador olha a venda média de um dia normal da loja. O Natal (loja fechada) distorce.",
         pergunta="Qual a venda média diária (unidades) de cada loja, contando só itens já lançados e excluindo os dias de Natal?",
         tabelas=[F, CAL, LOJA], formato="`loja_id`, `estado_id`, `media_diaria`, `dias`. Uma linha por loja.",
         dica="Primeiro some por loja e dia (CTE), depois tire a média. Fazer a média direto no fato dá média por item, não por dia.",
         sql=f"""-- Dois níveis de agregação: soma por loja e dia, depois média por loja.
WITH vendas_por_loja_dia AS (
    SELECT
        loja_id,
        data,
        SUM(unidades) AS unidades
    FROM {F}
    WHERE NOT antes_lancamento
    GROUP BY loja_id, data
)

SELECT
    vendas_por_loja_dia.loja_id,
    lojas.estado_id,
    ROUND(AVG(vendas_por_loja_dia.unidades), 1) AS media_diaria,
    COUNT(*) AS dias
FROM vendas_por_loja_dia
INNER JOIN {LOJA} AS lojas
    ON vendas_por_loja_dia.loja_id = lojas.loja_id
INNER JOIN {CAL} AS calendario
    ON vendas_por_loja_dia.data = calendario.data
WHERE COALESCE(calendario.evento_nome_1, '') != 'Christmas'
GROUP BY vendas_por_loja_dia.loja_id, lojas.estado_id
ORDER BY media_diaria DESC"""),
    dict(n=4, slug="dias-de-evento-por-tipo", nivel="intermediário", titulo="Dias de evento por tipo e ano",
         contexto="Antes de medir efeito de evento, é bom saber quantos dias de cada tipo existem por ano.",
         pergunta="Quantos dias de evento de cada tipo (Sporting, Cultural, National, Religious) houve em cada ano, considerando os dois campos de evento?",
         tabelas=[CAL], formato="`ano`, `sporting`, `cultural`, `national`, `religious`. Uma linha por ano.",
         dica="`COUNT(*) FILTER (WHERE ...)` ou `COUNT_IF(...)` deixa cada tipo virar uma coluna sem PIVOT.",
         sql=f"""-- Agregação condicional: uma coluna por tipo, contando o dia se qualquer um dos dois eventos for daquele tipo.
SELECT
    ano,
    COUNT(*) FILTER (WHERE 'Sporting' IN (evento_tipo_1, evento_tipo_2)) AS sporting,
    COUNT(*) FILTER (WHERE 'Cultural' IN (evento_tipo_1, evento_tipo_2)) AS cultural,
    COUNT(*) FILTER (WHERE 'National' IN (evento_tipo_1, evento_tipo_2)) AS national,
    COUNT(*) FILTER (WHERE 'Religious' IN (evento_tipo_1, evento_tipo_2)) AS religious
FROM {CAL}
GROUP BY ano
ORDER BY ano"""),
    dict(n=5, slug="preco-por-departamento-2016", nivel="intermediário", titulo="Preço médio por departamento em 2016",
         contexto="O preço do M5 é semanal (semana Walmart). Para olhar um ano, é preciso saber quais semanas são daquele ano.",
         pergunta="Em 2016, qual o preço médio, mínimo e máximo de cada departamento, e quantos itens distintos tiveram preço?",
         tabelas=[PRECOS, CAL, ITEM], formato="`departamento_id`, `preco_medio`, `preco_min`, `preco_max`, `itens`. Uma linha por departamento.",
         dica="Monte a lista de semanas de 2016 a partir do calendário (`data_inicio_semana_walmart`) e junte com os preços; depois junte com `dim_item` para o departamento.",
         sql=f"""-- Join com uma lista de semanas (DISTINCT) para não multiplicar linhas: o calendário tem 7 dias por semana.
WITH semanas_2016 AS (
    SELECT DISTINCT semana_walmart
    FROM {CAL}
    WHERE YEAR(data_inicio_semana_walmart) = 2016
)

SELECT
    itens.departamento_id,
    ROUND(AVG(precos.preco_venda), 2) AS preco_medio,
    MIN(precos.preco_venda) AS preco_min,
    MAX(precos.preco_venda) AS preco_max,
    COUNT(DISTINCT precos.item_id) AS itens
FROM {PRECOS} AS precos
INNER JOIN semanas_2016
    ON precos.semana_walmart = semanas_2016.semana_walmart
INNER JOIN {ITEM} AS itens
    ON precos.item_id = itens.item_id
GROUP BY itens.departamento_id
ORDER BY itens.departamento_id"""),
    dict(n=6, slug="dias-sem-venda-na-loja", nivel="intermediário", titulo="Dias em que a loja não vendeu nada",
         contexto="Um dia sem nenhuma venda na loja inteira é loja fechada, falha de sistema ou dado faltando. Vale saber quais são.",
         pergunta="Para cada loja, em quais dias (até 22/05/2016) não houve nenhuma unidade vendida?",
         tabelas=[CAL, LOJA, F], formato="`loja_id`, `data`, `evento_nome_1`. Uma linha por loja e dia sem venda.",
         dica="Combine todas as lojas com todos os dias (`CROSS JOIN`) e mantenha só os pares para os quais `NOT EXISTS` uma venda positiva.",
         sql=f"""-- Anti-join: todas as combinações loja × dia, menos as que têm alguma venda.
SELECT
    lojas.loja_id,
    calendario.data,
    calendario.evento_nome_1
FROM {LOJA} AS lojas
CROSS JOIN {CAL} AS calendario
WHERE
    calendario.data <= DATE'2016-05-22'
    AND NOT EXISTS (
        SELECT 1
        FROM {F} AS fato
        WHERE
            fato.loja_id = lojas.loja_id
            AND fato.data = calendario.data
            AND fato.unidades > 0
    )
ORDER BY lojas.loja_id, calendario.data"""),
    dict(n=7, slug="semana-contra-semana", nivel="intermediário", titulo="Variação contra a semana anterior por categoria",
         contexto="Na reunião de segunda, a pergunta é 'quanto variou contra a semana passada'.",
         pergunta="Para cada categoria (somando as lojas), quais foram as unidades das últimas 8 semanas completas e a variação percentual contra a semana anterior?",
         tabelas=["workspace.m5_marts.mart_demanda_semanal_categoria"],
         formato="`categoria_id`, `semana_walmart`, `unidades`, `unidades_semana_anterior`, `variacao_pct`. Uma linha por categoria e semana (8 por categoria).",
         dica="`LAG()` precisa ser calculado **antes** de filtrar as últimas 8 semanas, senão a primeira das 8 fica sem semana anterior.",
         sql="""-- Agrega por categoria e semana, aplica LAG e só depois filtra as 8 últimas (QUALIFY com ranking decrescente).
WITH por_categoria AS (
    SELECT
        categoria_id,
        semana_walmart,
        SUM(unidades) AS unidades
    FROM workspace.m5_marts.mart_demanda_semanal_categoria
    WHERE semana_completa
    GROUP BY categoria_id, semana_walmart
),

com_lag AS (
    SELECT
        categoria_id,
        semana_walmart,
        unidades,
        LAG(unidades) OVER (PARTITION BY categoria_id ORDER BY semana_walmart) AS unidades_semana_anterior
    FROM por_categoria
)

SELECT
    categoria_id,
    semana_walmart,
    unidades,
    unidades_semana_anterior,
    ROUND((unidades - unidades_semana_anterior) / unidades_semana_anterior, 4) AS variacao_pct
FROM com_lag
QUALIFY ROW_NUMBER() OVER (PARTITION BY categoria_id ORDER BY semana_walmart DESC) <= 8
ORDER BY categoria_id, semana_walmart"""),
    dict(n=8, slug="ranking-lojas-por-ano", nivel="intermediário", titulo="Ranking das lojas por receita em cada ano",
         contexto="A diretoria pergunta se a loja líder é sempre a mesma.",
         pergunta="Em cada ano, qual a posição de cada loja em receita?",
         tabelas=[F], formato="`ano`, `loja_id`, `receita`, `posicao`. Uma linha por ano e loja.",
         dica="`RANK()` com `PARTITION BY ano`. Pense na diferença para `DENSE_RANK` e `ROW_NUMBER` se houver empate.",
         sql=f"""-- RANK por ano sobre a receita agregada.
SELECT
    YEAR(data) AS ano,
    loja_id,
    ROUND(SUM(receita), 2) AS receita,
    RANK() OVER (PARTITION BY YEAR(data) ORDER BY SUM(receita) DESC) AS posicao
FROM {F}
GROUP BY YEAR(data), loja_id
ORDER BY ano, posicao"""),
    dict(n=9, slug="ultimo-preco-qualify", nivel="intermediário", titulo="Último preço de cada item em cada loja",
         contexto="O cadastro de preço tem uma linha por semana; o sistema de reposição só quer o preço vigente (o mais recente).",
         pergunta="Qual o último preço registrado de cada item em cada loja da Califórnia, e em que semana?",
         tabelas=[PRECOS], formato="`loja_id`, `item_id`, `semana_walmart`, `preco_venda`. Uma linha por loja e item.",
         dica="`ROW_NUMBER()` ordenando a semana de forma decrescente e `QUALIFY ... = 1`. Sem `QUALIFY`, precisaria de subconsulta.",
         sql=f"""-- Deduplicação: numera as semanas de cada loja×item da mais nova para a mais velha e fica com a primeira.
SELECT
    loja_id,
    item_id,
    semana_walmart,
    preco_venda
FROM {PRECOS}
WHERE estado_id = 'CA'
QUALIFY ROW_NUMBER() OVER (PARTITION BY loja_id, item_id ORDER BY semana_walmart DESC) = 1
ORDER BY loja_id, item_id"""),
    dict(n=10, slug="pivot-categoria-ano", nivel="intermediário", titulo="Unidades por categoria em colunas por ano",
         contexto="Para colar numa apresentação, o formato 'categoria nas linhas, ano nas colunas' é o mais pedido.",
         pergunta="Quantas unidades cada categoria vendeu em cada ano de 2011 a 2016, com um ano por coluna?",
         tabelas=[F], formato="`categoria_id`, `a2011`, `a2012`, `a2013`, `a2014`, `a2015`, `a2016`. Uma linha por categoria.",
         dica="`PIVOT (SUM(unidades) FOR ano IN (2011 AS a2011, ...))` sobre uma subconsulta com só as três colunas necessárias.",
         sql=f"""-- PIVOT: a subconsulta entrega só categoria, ano e unidades; o PIVOT agrupa pelo que sobra (categoria).
SELECT *
FROM (
    SELECT
        categoria_id,
        YEAR(data) AS ano,
        unidades
    FROM {F}
)
PIVOT (
    SUM(unidades)
    FOR ano IN (2011 AS a2011, 2012 AS a2012, 2013 AS a2013, 2014 AS a2014, 2015 AS a2015, 2016 AS a2016)
)
ORDER BY categoria_id"""),
    # ------------------------------------------------------------------ avançados (11-22)
    dict(n=11, slug="media-movel-7-dias", nivel="avançado", titulo="Média móvel de 7 dias de uma série",
         contexto="Para enxergar tendência num item de giro alto, o planejador suaviza a venda diária com 7 dias (uma semana inteira tira o efeito do dia da semana).",
         pergunta="Para a série `FOODS_3_090_CA_1`, em janeiro e fevereiro de 2016, qual a venda diária e a média móvel dos últimos 7 dias (incluindo o dia)?",
         tabelas=[F], formato="`data`, `unidades`, `media_movel_7d`, `dias_na_janela`. Uma linha por dia.",
         dica="Frame `ROWS BETWEEN 6 PRECEDING AND CURRENT ROW`. Cuidado: se filtrar janeiro antes da window, os primeiros dias de janeiro perdem os dias de dezembro.",
         sql=f"""-- A window roda num período maior (desde 25/12) e o filtro de jan-fev vem depois, para a janela dos primeiros dias estar cheia.
WITH serie AS (
    SELECT
        data,
        unidades,
        AVG(unidades) OVER (ORDER BY data ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS media_movel_7d,
        COUNT(*) OVER (ORDER BY data ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS dias_na_janela
    FROM {F}
    WHERE serie_id = 'FOODS_3_090_CA_1' AND data BETWEEN DATE'2015-12-25' AND DATE'2016-02-29'
)

SELECT
    data,
    unidades,
    ROUND(media_movel_7d, 2) AS media_movel_7d,
    dias_na_janela
FROM serie
WHERE data >= DATE'2016-01-01'
ORDER BY data"""),
    dict(n=12, slug="rows-contra-range", nivel="avançado", titulo="ROWS contra RANGE quando falta dia",
         contexto="Se um dia some da série (aqui: tiramos o Natal), 'as últimas 28 linhas' e 'os últimos 28 dias' deixam de ser a mesma coisa.",
         pergunta="Para o total diário da loja CA_1 sem os dias de Natal, compare em dezembro de 2015 e janeiro de 2016 a média das últimas 28 linhas (ROWS) com a média dos últimos 28 dias de calendário (RANGE).",
         tabelas=[F], formato="`data`, `unidades`, `media_28_linhas`, `media_28_dias`, `linhas_na_janela_range`. Uma linha por dia.",
         dica="Ordene por um número de dia (`DATEDIFF(data, DATE'2011-01-29')`) e use `RANGE BETWEEN 27 PRECEDING AND CURRENT ROW`. Depois do Natal, a janela RANGE tem 27 linhas e a ROWS anda um dia a mais para trás.",
         sql=f"""-- Mesma média, dois frames. Sem o Natal, ROWS pega 28 linhas (29 dias de calendário) e RANGE pega 27 linhas (28 dias).
WITH loja_dia AS (
    SELECT
        data,
        SUM(unidades) AS unidades
    FROM {F}
    WHERE loja_id = 'CA_1' AND NOT (MONTH(data) = 12 AND DAY(data) = 25)
    GROUP BY data
),

janelas AS (
    SELECT
        data,
        unidades,
        AVG(unidades) OVER (ORDER BY data ROWS BETWEEN 27 PRECEDING AND CURRENT ROW) AS media_28_linhas,
        AVG(unidades) OVER (
            ORDER BY DATEDIFF(data, DATE'2011-01-29') RANGE BETWEEN 27 PRECEDING AND CURRENT ROW
        ) AS media_28_dias,
        COUNT(*) OVER (
            ORDER BY DATEDIFF(data, DATE'2011-01-29') RANGE BETWEEN 27 PRECEDING AND CURRENT ROW
        ) AS linhas_na_janela_range
    FROM loja_dia
)

SELECT
    data,
    unidades,
    ROUND(media_28_linhas, 1) AS media_28_linhas,
    ROUND(media_28_dias, 1) AS media_28_dias,
    linhas_na_janela_range
FROM janelas
WHERE data BETWEEN DATE'2015-12-01' AND DATE'2016-01-31'
ORDER BY data"""),
    dict(n=13, slug="acumulado-no-ano", nivel="avançado", titulo="Acumulado do ano e quanto do ano já foi vendido",
         contexto="Acompanhamento de meta: em cada mês, quanto do ano a categoria já vendeu.",
         pergunta="Para cada categoria em 2015, quais as unidades de cada mês, o acumulado até o mês e o acumulado como fração do total do ano?",
         tabelas=[F], formato="`categoria_id`, `mes`, `unidades`, `acumulado`, `pct_do_ano`. Uma linha por categoria e mês (12 por categoria).",
         dica="Duas windows na mesma partição: uma com `ORDER BY mes ROWS UNBOUNDED PRECEDING` (acumulado) e outra sem `ORDER BY` (total do ano).",
         sql=f"""-- Acumulado e total na mesma partição; a sem ORDER BY enxerga a partição inteira.
WITH por_mes AS (
    SELECT
        categoria_id,
        MONTH(data) AS mes,
        SUM(unidades) AS unidades
    FROM {F}
    WHERE YEAR(data) = 2015
    GROUP BY categoria_id, MONTH(data)
)

SELECT
    categoria_id,
    mes,
    unidades,
    SUM(unidades) OVER (PARTITION BY categoria_id ORDER BY mes ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS acumulado,
    ROUND(
        SUM(unidades) OVER (PARTITION BY categoria_id ORDER BY mes ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
        / SUM(unidades) OVER (PARTITION BY categoria_id), 4
    ) AS pct_do_ano
FROM por_mes
ORDER BY categoria_id, mes"""),
    dict(n=14, slug="top-3-por-departamento", nivel="avançado", titulo="Top 3 itens por departamento em cada loja",
         contexto="Para a revisão de gôndola, cada gerente de loja quer os 3 campeões de cada departamento.",
         pergunta="Em 2015, quais os 3 itens com mais unidades em cada departamento de cada loja?",
         tabelas=[F], formato="`loja_id`, `departamento_id`, `posicao`, `item_id`, `unidades`. Três linhas por loja e departamento.",
         dica="Top-N por grupo: `ROW_NUMBER() OVER (PARTITION BY loja_id, departamento_id ORDER BY unidades DESC, item_id)` e `QUALIFY posicao <= 3`.",
         sql=f"""-- Top-N por grupo com QUALIFY; o item_id no ORDER BY desempata de forma determinística.
SELECT
    loja_id,
    departamento_id,
    ROW_NUMBER() OVER (PARTITION BY loja_id, departamento_id ORDER BY SUM(unidades) DESC, item_id) AS posicao,
    item_id,
    SUM(unidades) AS unidades
FROM {F}
WHERE YEAR(data) = 2015
GROUP BY loja_id, departamento_id, item_id
QUALIFY posicao <= 3
ORDER BY loja_id, departamento_id, posicao"""),
    dict(n=15, slug="gaps-and-islands-dias-sem-venda", nivel="avançado", titulo="Maiores sequências de dias sem venda (gaps and islands)",
         contexto="Uma sequência longa de zeros num item que vende pode ser ruptura. O primeiro passo é achar as sequências.",
         pergunta="Na loja CA_1, depois do lançamento de cada item, quais são as 10 maiores sequências de dias consecutivos com zero unidades?",
         tabelas=[F], formato="`serie_id`, `inicio`, `fim`, `dias`. Uma linha por sequência, as 10 maiores.",
         dica="Nos dias com zero, `data - ROW_NUMBER()` (em dias) é constante dentro de uma sequência contínua: isso vira a chave do grupo.",
         sql=f"""-- Gaps and islands: data menos a posição na série dá o mesmo valor para dias consecutivos.
WITH dias_zerados AS (
    SELECT
        serie_id,
        data,
        DATE_SUB(data, CAST(ROW_NUMBER() OVER (PARTITION BY serie_id ORDER BY data) AS INT)) AS ilha
    FROM {F}
    WHERE loja_id = 'CA_1' AND NOT antes_lancamento AND unidades = 0
)

SELECT
    serie_id,
    MIN(data) AS inicio,
    MAX(data) AS fim,
    COUNT(*) AS dias
FROM dias_zerados
GROUP BY serie_id, ilha
ORDER BY dias DESC, serie_id
LIMIT 10"""),
    dict(n=16, slug="quartis-de-preco", nivel="avançado", titulo="Quartis de preço dentro de cada categoria",
         contexto="Para estratégia de sortimento, os itens são divididos em faixas de preço dentro da categoria.",
         pergunta="Com o preço médio de 2015 de cada item (todas as lojas), divida os itens de cada categoria em 4 quartis e mostre a faixa de preço e quantos itens cada quartil tem.",
         tabelas=[PRECOS, CAL, ITEM], formato="`categoria_id`, `quartil`, `itens`, `preco_min`, `preco_max`. Quatro linhas por categoria.",
         dica="Primeiro o preço médio por item (CTE), depois `NTILE(4) OVER (PARTITION BY categoria_id ORDER BY preco)`, depois agregue por quartil.",
         sql=f"""-- NTILE divide a lista ordenada em 4 grupos de tamanho quase igual.
WITH semanas_2015 AS (
    SELECT DISTINCT semana_walmart
    FROM {CAL}
    WHERE YEAR(data_inicio_semana_walmart) = 2015
),

preco_por_item AS (
    SELECT
        itens.categoria_id,
        precos.item_id,
        AVG(precos.preco_venda) AS preco_medio
    FROM {PRECOS} AS precos
    INNER JOIN semanas_2015
        ON precos.semana_walmart = semanas_2015.semana_walmart
    INNER JOIN {ITEM} AS itens
        ON precos.item_id = itens.item_id
    GROUP BY itens.categoria_id, precos.item_id
),

com_quartil AS (
    SELECT
        *,
        NTILE(4) OVER (PARTITION BY categoria_id ORDER BY preco_medio) AS quartil
    FROM preco_por_item
)

SELECT
    categoria_id,
    quartil,
    COUNT(*) AS itens,
    ROUND(MIN(preco_medio), 2) AS preco_min,
    ROUND(MAX(preco_medio), 2) AS preco_max
FROM com_quartil
GROUP BY categoria_id, quartil
ORDER BY categoria_id, quartil"""),
    dict(n=17, slug="unpivot-snap", nivel="avançado", titulo="UNPIVOT das flags de SNAP",
         contexto="No calendário cru, o SNAP vem em três colunas (`snap_CA`, `snap_TX`, `snap_WI`). Para comparar estados é melhor uma linha por estado.",
         pergunta="Em 2015, quantos dias de SNAP cada estado teve em cada mês?",
         tabelas=["workspace.m5_raw.calendar"], formato="`estado`, `mes`, `dias_snap`. Uma linha por estado e mês.",
         dica="`UNPIVOT (snap FOR estado IN (snap_CA AS CA, snap_TX AS TX, snap_WI AS WI))` transforma as três colunas em pares estado/valor.",
         sql="""-- UNPIVOT: três colunas viram duas (estado, snap), com uma linha por estado.
SELECT
    estado,
    month AS mes,
    COUNT_IF(snap = 1) AS dias_snap
FROM (
    SELECT month, year, snap_CA, snap_TX, snap_WI
    FROM workspace.m5_raw.calendar
)
UNPIVOT (snap FOR estado IN (snap_CA AS CA, snap_TX AS TX, snap_WI AS WI))
WHERE year = 2015
GROUP BY estado, month
ORDER BY estado, mes"""),
    dict(n=18, slug="antes-e-depois-do-evento", nivel="avançado", titulo="Venda nos 3 dias antes e depois de cada evento",
         contexto="Alguns eventos antecipam compra (o consumidor abastece antes) e outros deixam ressaca depois.",
         pergunta="Para cada dia de evento de 2015, qual a média diária de unidades de FOODS na Califórnia nos 3 dias antes e nos 3 dias depois?",
         tabelas=[CAL, EC], formato="`data`, `evento_nome_1`, `media_3_dias_antes`, `media_3_dias_depois`. Uma linha por dia de evento.",
         dica="Join por intervalo de datas: `ON vendas.data BETWEEN DATE_SUB(evento.data, 3) AND DATE_SUB(evento.data, 1)` e outro para depois. `AVG(CASE ...)` separa os dois lados num join só.",
         sql=f"""-- Join por intervalo (non-equi join): cada evento casa com os 3 dias antes e os 3 depois; CASE separa os lados.
WITH eventos AS (
    SELECT data, evento_nome_1
    FROM {CAL}
    WHERE tem_evento AND YEAR(data) = 2015
),

vendas AS (
    SELECT data, unidades
    FROM {EC}
    WHERE estado_id = 'CA' AND categoria_id = 'FOODS'
)

SELECT
    eventos.data,
    eventos.evento_nome_1,
    ROUND(AVG(CASE WHEN vendas.data < eventos.data THEN vendas.unidades END), 0) AS media_3_dias_antes,
    ROUND(AVG(CASE WHEN vendas.data > eventos.data THEN vendas.unidades END), 0) AS media_3_dias_depois
FROM eventos
INNER JOIN vendas
    ON vendas.data BETWEEN DATE_SUB(eventos.data, 3) AND DATE_ADD(eventos.data, 3)
    AND vendas.data != eventos.data
GROUP BY eventos.data, eventos.evento_nome_1
ORDER BY eventos.data"""),
    dict(n=19, slug="time-travel-delta", nivel="avançado", titulo="Time travel no Delta: o fato antes e depois do incremental",
         contexto="O `fct_vendas_diarias` recebeu um MERGE incremental com 28 dias novos. O Delta guarda as versões anteriores.",
         pergunta="Quantas linhas e qual o último dia o fato tinha na versão imediatamente anterior ao MERGE, e quantas tem hoje?",
         tabelas=[F], formato="`momento`, `linhas`, `ultimo_dia`. Duas linhas (antes do merge, atual).",
         dica="`DESCRIBE HISTORY` mostra as versões e a operação de cada uma (olhe só `version`, `timestamp` e `operation`). Depois, `SELECT ... FROM tabela VERSION AS OF <n>`.",
         sql=f"""-- 1) Ache a versão do MERGE no histórico (colunas version, timestamp, operation).
DESCRIBE HISTORY {F}
;
-- 2) Compare a versão anterior ao MERGE com a atual. No meu build o MERGE foi a versão 27, então a anterior é a 26;
--    no seu workspace o número pode ser outro.
SELECT 'antes do merge' AS momento, COUNT(*) AS linhas, MAX(data) AS ultimo_dia
FROM {F} VERSION AS OF 26
UNION ALL
SELECT 'atual' AS momento, COUNT(*) AS linhas, MAX(data) AS ultimo_dia
FROM {F}"""),
    dict(n=20, slug="corrigir-consulta-errada", nivel="avançado", titulo="Corrija a consulta: a receita está inflada",
         contexto="""Um colega escreveu a consulta abaixo para a receita de 2016 de cada item na loja CA_1, e os totais vieram centenas de vezes maiores do que a coluna `receita` do fato mostra.

```sql
SELECT
    vendas.item_id,
    SUM(vendas.unidades * precos.preco_venda) AS receita_2016
FROM workspace.m5_marts.fct_vendas_diarias AS vendas
INNER JOIN workspace.m5_staging.stg_m5__precos AS precos
    ON vendas.item_id = precos.item_id
    AND vendas.loja_id = precos.loja_id
WHERE vendas.loja_id = 'CA_1' AND YEAR(vendas.data) = 2016
GROUP BY vendas.item_id
```""",
         pergunta="O que está errado e como fica a consulta correta? Prove contando as linhas do fato filtrado antes e depois do join.",
         tabelas=[F, PRECOS], formato="`item_id`, `receita_2016`, `receita_2016_pelo_fato`. Uma linha por item; as duas receitas devem bater.",
         dica="Qual é o grão de cada tabela? O preço tem uma linha por semana. Quantas linhas de preço cada venda diária encontra nesse join?",
         sql=f"""-- O erro: o join não usa a semana, então cada dia de venda casa com TODAS as semanas de preço do item na loja
-- (fan-out: 436.007 linhas do fato viram 99.872.916, ~229 por dia) e o SUM soma a venda do dia uma vez para cada semana de preço.
-- Correção: juntar também pela semana Walmart. A coluna receita do fato serve de prova.
SELECT
    vendas.item_id,
    ROUND(SUM(vendas.unidades * precos.preco_venda), 2) AS receita_2016,
    ROUND(SUM(vendas.receita), 2) AS receita_2016_pelo_fato
FROM {F} AS vendas
INNER JOIN {PRECOS} AS precos
    ON vendas.item_id = precos.item_id
    AND vendas.loja_id = precos.loja_id
    AND vendas.semana_walmart = precos.semana_walmart
WHERE vendas.loja_id = 'CA_1' AND YEAR(vendas.data) = 2016
GROUP BY vendas.item_id
ORDER BY receita_2016 DESC"""),
    dict(n=21, slug="dias-ate-a-proxima-venda", nivel="avançado", titulo="Dias até a próxima venda com LEAD",
         contexto="O intervalo entre vendas é a base do ADI (Syntetos-Boylan). Aqui você calcula olhando para a frente.",
         pergunta="Na loja CA_1, para cada categoria, qual a média e o máximo de dias entre uma venda e a próxima venda do mesmo item?",
         tabelas=[F], formato="`categoria_id`, `intervalo_medio_dias`, `intervalo_maximo_dias`, `vendas`. Uma linha por categoria.",
         dica="Filtre só os dias com venda e use `LEAD(data) OVER (PARTITION BY serie_id ORDER BY data)`. A última venda de cada série fica sem próxima (nulo) e não entra na média.",
         sql=f"""-- LEAD olha a linha seguinte; com o filtro unidades > 0 antes, a 'seguinte' é a próxima venda.
WITH proxima AS (
    SELECT
        categoria_id,
        serie_id,
        data,
        LEAD(data) OVER (PARTITION BY serie_id ORDER BY data) AS proxima_venda
    FROM {F}
    WHERE loja_id = 'CA_1' AND unidades > 0
)

SELECT
    categoria_id,
    ROUND(AVG(DATEDIFF(proxima_venda, data)), 2) AS intervalo_medio_dias,
    MAX(DATEDIFF(proxima_venda, data)) AS intervalo_maximo_dias,
    COUNT(*) AS vendas
FROM proxima
WHERE proxima_venda IS NOT NULL
GROUP BY categoria_id
ORDER BY categoria_id"""),
    dict(n=22, slug="mediana-e-percentis-de-preco", nivel="avançado", titulo="Mediana e percentis de preço por departamento",
         contexto="Média de preço engana quando há poucos itens muito caros. Mediana e percentis mostram a distribuição.",
         pergunta="Na última semana com preço, quais o percentil 25, a mediana e o percentil 75 do preço em cada departamento (todas as lojas)?",
         tabelas=[PRECOS, ITEM], formato="`departamento_id`, `p25`, `mediana`, `p75`, `precos`. Uma linha por departamento.",
         dica="`PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY preco_venda)`. A última semana sai de uma subconsulta escalar com `MAX`.",
         sql=f"""-- PERCENTILE_CONT interpola entre os dois valores do meio quando a contagem é par.
SELECT
    itens.departamento_id,
    ROUND(PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY precos.preco_venda), 2) AS p25,
    ROUND(PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY precos.preco_venda), 2) AS mediana,
    ROUND(PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY precos.preco_venda), 2) AS p75,
    COUNT(*) AS precos
FROM {PRECOS} AS precos
INNER JOIN {ITEM} AS itens
    ON precos.item_id = itens.item_id
WHERE precos.semana_walmart = (SELECT MAX(semana_walmart) FROM {PRECOS})
GROUP BY itens.departamento_id
ORDER BY itens.departamento_id"""),
    # ------------------------------------------------------------------ desafios (23-30)
    dict(n=23, slug="refazer-o-abc", nivel="desafio", titulo="Refaça o ABC da CA_1 do zero e confira com o mart",
         contexto="Auditoria: a classificação ABC do `mart_abc_xyz` precisa ser reproduzível por alguém que só leu a definição em `docs/metricas.md`.",
         pergunta="Recalcule a classe ABC das séries da loja CA_1 (valor nas últimas 52 semanas completas, A < 80% e B < 95% da participação acumulada até a série anterior) e conte quantas séries batem e quantas divergem do mart.",
         tabelas=[SEM, "workspace.m5_marts.mart_abc_xyz"], formato="`classe_mart`, `classe_recalculada`, `series`. Uma linha por combinação (o ideal é só a diagonal).",
         dica="Quatro passos: (1) as 52 últimas semanas completas com `DENSE_RANK`; (2) valor por série; (3) participação acumulada com window e desempate por `serie_id`; (4) `CASE` com o acumulado anterior. Depois junte com o mart.",
         sql=f"""-- Reproduz a lógica do mart sem usar o mart, e só no fim compara.
WITH semanas AS (
    SELECT semana_walmart, DENSE_RANK() OVER (ORDER BY semana_walmart DESC) AS semanas_atras
    FROM {SEM}
    WHERE dias_na_semana = 7
    GROUP BY semana_walmart
),

valor AS (
    SELECT
        vendas.serie_id,
        COALESCE(SUM(vendas.receita), 0) AS valor
    FROM {SEM} AS vendas
    INNER JOIN semanas
        ON vendas.semana_walmart = semanas.semana_walmart
    WHERE semanas.semanas_atras <= 52 AND vendas.loja_id = 'CA_1'
    GROUP BY vendas.serie_id
),

acumulado AS (
    SELECT
        serie_id,
        SUM(valor) OVER (ORDER BY valor DESC, serie_id ASC ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING)
        / SUM(valor) OVER () AS acumulado_anterior
    FROM valor
),

recalculado AS (
    SELECT
        serie_id,
        CASE
            WHEN COALESCE(acumulado_anterior, 0) < 0.80 THEN 'A'
            WHEN acumulado_anterior < 0.95 THEN 'B'
            ELSE 'C'
        END AS classe_recalculada
    FROM acumulado
)

SELECT
    mart.classe_abc AS classe_mart,
    recalculado.classe_recalculada,
    COUNT(*) AS series
FROM recalculado
INNER JOIN workspace.m5_marts.mart_abc_xyz AS mart
    ON recalculado.serie_id = mart.serie_id
GROUP BY mart.classe_abc, recalculado.classe_recalculada
ORDER BY classe_mart, classe_recalculada"""),
    dict(n=24, slug="syntetos-boylan-na-mao", nivel="desafio", titulo="Syntetos-Boylan de três séries, na mão",
         contexto="Entender a classificação de intermitência passa por calculá-la uma vez sem macro.",
         pergunta="Para as séries `FOODS_3_090_CA_1`, `HOBBIES_1_001_CA_1` e `HOUSEHOLD_1_118_TX_2`, calcule no grão diário o ADI (média dos intervalos entre vendas, a partir da primeira venda), o CV² dos tamanhos não nulos e a classe, e compare com o mart.",
         tabelas=[F, "workspace.m5_marts.mart_intermitencia"], formato="`serie_id`, `adi`, `cv2`, `classe`, `classe_no_mart`. Uma linha por série.",
         dica="Intervalo: `DATEDIFF(data, LAG(data))` só nos dias com venda. CV² = `POWER(STDDEV_POP(unidades) / AVG(unidades), 2)` nos dias com venda. Cortes: 1,32 e 0,49.",
         sql=f"""-- Mesma lógica do mart_intermitencia, escrita por extenso.
WITH vendas AS (
    SELECT
        serie_id,
        unidades,
        DATEDIFF(data, LAG(data) OVER (PARTITION BY serie_id ORDER BY data)) AS intervalo
    FROM {F}
    WHERE serie_id IN ('FOODS_3_090_CA_1', 'HOBBIES_1_001_CA_1', 'HOUSEHOLD_1_118_TX_2') AND unidades > 0
),

metricas AS (
    SELECT
        serie_id,
        AVG(intervalo) AS adi,
        POWER(STDDEV_POP(unidades) / AVG(unidades), 2) AS cv2
    FROM vendas
    GROUP BY serie_id
)

SELECT
    metricas.serie_id,
    ROUND(metricas.adi, 4) AS adi,
    ROUND(metricas.cv2, 4) AS cv2,
    CASE
        WHEN metricas.adi < 1.32 AND metricas.cv2 < 0.49 THEN 'smooth'
        WHEN metricas.adi < 1.32 THEN 'erratic'
        WHEN metricas.cv2 < 0.49 THEN 'intermittent'
        ELSE 'lumpy'
    END AS classe,
    mart.classe_sb_diaria AS classe_no_mart
FROM metricas
INNER JOIN workspace.m5_marts.mart_intermitencia AS mart
    ON metricas.serie_id = mart.serie_id
ORDER BY metricas.serie_id"""),
    dict(n=25, slug="uplift-do-super-bowl", nivel="desafio", titulo="Uplift do Super Bowl, ano a ano",
         contexto="Eventos esportivos mexem em alimentos e bebidas. O mart calcula uplift contra o mesmo dia da semana nas 4 semanas anteriores sem evento.",
         pergunta="Reproduza, para FOODS na Califórnia, o uplift de cada Super Bowl (2011–2016) e compare com o valor do `mart_uplift_eventos`.",
         tabelas=[EC, "workspace.m5_marts.mart_uplift_eventos"], formato="`data`, `unidades`, `base_recalculada`, `uplift_recalculado`, `uplift_no_mart`. Uma linha por Super Bowl.",
         dica="Partição por dia da semana, `ROWS BETWEEN 4 PRECEDING AND 1 PRECEDING` e `AVG(CASE WHEN NOT tem_evento THEN unidades END)`. Calcule a window na série inteira e só depois filtre o Super Bowl.",
         sql=f"""-- A window precisa ver as semanas anteriores; o filtro do evento vem depois.
WITH base AS (
    SELECT
        data,
        evento_nome_1,
        unidades,
        AVG(CASE WHEN NOT tem_evento THEN unidades END) OVER (
            PARTITION BY dia_semana_nome ORDER BY data ROWS BETWEEN 4 PRECEDING AND 1 PRECEDING
        ) AS base_recalculada
    FROM {EC}
    WHERE estado_id = 'CA' AND categoria_id = 'FOODS'
)

SELECT
    base.data,
    base.unidades,
    ROUND(base.base_recalculada, 2) AS base_recalculada,
    ROUND(base.unidades / base.base_recalculada - 1, 4) AS uplift_recalculado,
    mart.uplift_pct AS uplift_no_mart
FROM base
LEFT JOIN workspace.m5_marts.mart_uplift_eventos AS mart
    ON base.data = mart.data AND mart.estado_id = 'CA' AND mart.categoria_id = 'FOODS'
WHERE base.evento_nome_1 = 'SuperBowl'
ORDER BY base.data"""),
    dict(n=26, slug="provaveis-rupturas", nivel="desafio", titulo="Prováveis rupturas em itens de giro alto",
         contexto="O M5 não tem estoque, mas um item que vende 5+ unidades por dia e fica uma semana inteira zerado provavelmente faltou na gôndola. É um indício, não prova.",
         pergunta="Na loja CA_1, quantas sequências de 7 ou mais dias seguidos com zero existem em séries com média de 5 ou mais unidades por dia (depois do lançamento), por categoria, e quantas séries foram afetadas?",
         tabelas=[F], formato="`categoria_id`, `sequencias`, `series_afetadas`, `dias_zerados`. Uma linha por categoria.",
         dica="Combine o exercício 15 (gaps and islands) com um filtro de giro calculado numa CTE à parte (média diária por série).",
         sql=f"""-- Gaps and islands + filtro de giro. 'Provável ruptura' é hipótese; o dado não tem estoque para confirmar.
WITH giro AS (
    SELECT serie_id, categoria_id, AVG(unidades) AS media_diaria
    FROM {F}
    WHERE loja_id = 'CA_1' AND NOT antes_lancamento
    GROUP BY serie_id, categoria_id
    HAVING AVG(unidades) >= 5
),

zeros AS (
    SELECT
        fato.serie_id,
        giro.categoria_id,
        fato.data,
        DATE_SUB(fato.data, CAST(ROW_NUMBER() OVER (PARTITION BY fato.serie_id ORDER BY fato.data) AS INT)) AS ilha
    FROM {F} AS fato
    INNER JOIN giro
        ON fato.serie_id = giro.serie_id
    WHERE fato.loja_id = 'CA_1' AND NOT fato.antes_lancamento AND fato.unidades = 0
),

sequencias AS (
    SELECT serie_id, categoria_id, ilha, COUNT(*) AS dias
    FROM zeros
    GROUP BY serie_id, categoria_id, ilha
    HAVING COUNT(*) >= 7
)

SELECT
    categoria_id,
    COUNT(*) AS sequencias,
    COUNT(DISTINCT serie_id) AS series_afetadas,
    SUM(dias) AS dias_zerados
FROM sequencias
GROUP BY categoria_id
ORDER BY categoria_id"""),
    dict(n=27, slug="coorte-de-lancamentos", nivel="desafio", titulo="Coorte de lançamentos: como vendem as primeiras 8 semanas",
         contexto="Forecast de item novo usa análogos: como itens lançados antes se comportaram no começo.",
         pergunta="Para itens lançados (primeira venda) depois de 31/03/2011, agrupados por trimestre de lançamento, qual a média semanal de unidades nas 8 primeiras semanas e quantas séries há em cada coorte?",
         tabelas=[PV, SEM], formato="`trimestre_lancamento`, `series`, `media_semanal_8s`. Uma linha por trimestre.",
         dica="Numere as semanas de cada série a partir da primeira (`ROW_NUMBER` em `int_m5__vendas_semanais`, que já começa na primeira venda) e fique com as 8 primeiras.",
         sql=f"""-- Coorte = trimestre da primeira venda. 31/03/2011 corta quem já estava à venda quando o M5 começa.
WITH semanas_da_serie AS (
    SELECT
        serie_id,
        unidades,
        ROW_NUMBER() OVER (PARTITION BY serie_id ORDER BY semana_walmart) AS semana_de_vida
    FROM {SEM}
),

coorte AS (
    SELECT
        serie_id,
        CONCAT(YEAR(data_primeira_venda), '-T', QUARTER(data_primeira_venda)) AS trimestre_lancamento
    FROM {PV}
    WHERE data_primeira_venda > DATE'2011-03-31'
)

SELECT
    coorte.trimestre_lancamento,
    COUNT(DISTINCT coorte.serie_id) AS series,
    ROUND(AVG(semanas_da_serie.unidades), 2) AS media_semanal_8s
FROM coorte
INNER JOIN semanas_da_serie
    ON coorte.serie_id = semanas_da_serie.serie_id
WHERE semanas_da_serie.semana_de_vida <= 8
GROUP BY coorte.trimestre_lancamento
ORDER BY coorte.trimestre_lancamento"""),
    dict(n=28, slug="elasticidade-por-faixa", nivel="desafio", titulo="Elasticidade por faixa de variação de preço",
         contexto="Cortes pequenos e cortes grandes de preço não costumam ter o mesmo efeito.",
         pergunta="Agrupando as mudanças de preço do `mart_preco_volume` em faixas de variação (≤ -20%, -20% a -10%, -10% a -5%, 5% a 10%, 10% a 20%, > 20%), qual a mediana da variação de volume e da elasticidade, e quantas mudanças há em cada faixa?",
         tabelas=["workspace.m5_marts.mart_preco_volume"], formato="`faixa`, `ordem`, `mudancas`, `variacao_volume_mediana`, `elasticidade_mediana`. Uma linha por faixa.",
         dica="Um `CASE` cria a faixa e outro dá a ordem; agregue com `PERCENTILE_CONT(0.5)`.",
         sql="""-- Buckets com CASE; a coluna ordem evita ordenar as faixas em ordem alfabética.
WITH faixas AS (
    SELECT
        variacao_volume_pct,
        elasticidade_arco,
        CASE
            WHEN variacao_preco_pct <= -0.20 THEN '1. até -20%'
            WHEN variacao_preco_pct <= -0.10 THEN '2. -20% a -10%'
            WHEN variacao_preco_pct < 0 THEN '3. -10% a -5%'
            WHEN variacao_preco_pct < 0.10 THEN '4. +5% a +10%'
            WHEN variacao_preco_pct < 0.20 THEN '5. +10% a +20%'
            ELSE '6. acima de +20%'
        END AS faixa
    FROM workspace.m5_marts.mart_preco_volume
    WHERE elasticidade_arco IS NOT NULL
)

SELECT
    faixa,
    CAST(LEFT(faixa, 1) AS INT) AS ordem,
    COUNT(*) AS mudancas,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY variacao_volume_pct), 4) AS variacao_volume_mediana,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY elasticidade_arco), 4) AS elasticidade_mediana
FROM faixas
GROUP BY faixa
ORDER BY ordem"""),
    dict(n=29, slug="correlacao-entre-lojas", nivel="desafio", titulo="Lojas que se movem juntas (correlação)",
         contexto="Se duas lojas têm demanda muito correlacionada, um choque numa costuma aparecer na outra, o que interessa a quem planeja o CD.",
         pergunta="Para cada par de lojas do mesmo estado e cada categoria, qual a correlação das unidades semanais (semanas completas)?",
         tabelas=["workspace.m5_marts.mart_demanda_semanal_categoria"], formato="`estado_id`, `categoria_id`, `loja_a`, `loja_b`, `correlacao`, `semanas`. Uma linha por par e categoria.",
         dica="Self-join da tabela com ela mesma por estado, categoria e semana, com `loja_a < loja_b` para não repetir pares; `CORR(a.unidades, b.unidades)`.",
         sql="""-- Self-join com desigualdade para pegar cada par uma vez só; CORR é agregação.
WITH semanas AS (
    SELECT estado_id, categoria_id, loja_id, semana_walmart, unidades
    FROM workspace.m5_marts.mart_demanda_semanal_categoria
    WHERE semana_completa
)

SELECT
    loja_a.estado_id,
    loja_a.categoria_id,
    loja_a.loja_id AS loja_a,
    loja_b.loja_id AS loja_b,
    ROUND(CORR(loja_a.unidades, loja_b.unidades), 3) AS correlacao,
    COUNT(*) AS semanas
FROM semanas AS loja_a
INNER JOIN semanas AS loja_b
    ON loja_a.estado_id = loja_b.estado_id
    AND loja_a.categoria_id = loja_b.categoria_id
    AND loja_a.semana_walmart = loja_b.semana_walmart
    AND loja_a.loja_id < loja_b.loja_id
GROUP BY loja_a.estado_id, loja_a.categoria_id, loja_a.loja_id, loja_b.loja_id
ORDER BY loja_a.estado_id, loja_a.categoria_id, correlacao DESC"""),
    dict(n=30, slug="naive-sazonal-contra-media-movel", nivel="desafio", titulo="Forecast ingênuo: naive sazonal contra média móvel",
         contexto="Antes de qualquer modelo, o Forecast Lab precisa de uma linha de base. Duas clássicas: repetir o mesmo dia da semana passada (naive sazonal) e a média dos últimos 28 dias.",
         pergunta="Nos últimos 28 dias do M5 (25/04 a 22/05/2016), para cada estado e categoria (total diário), qual o MAE e o MAPE de cada método, e qual ganhou?",
         tabelas=[EC], formato="`estado_id`, `categoria_id`, `mae_naive_sazonal`, `mae_media_28d`, `mape_naive_sazonal`, `mape_media_28d`, `vencedor`. Uma linha por estado e categoria.",
         dica="`LAG(unidades, 7)` dá o naive sazonal; `AVG(unidades) OVER (... ROWS BETWEEN 28 PRECEDING AND 1 PRECEDING)` dá a média móvel sem olhar o próprio dia (sem vazamento). Calcule as duas na série inteira e só depois filtre os 28 dias.",
         sql=f"""-- Duas previsões sem olhar o futuro: LAG 7 e média dos 28 dias anteriores (frame termina em 1 PRECEDING).
WITH previsoes AS (
    SELECT
        estado_id,
        categoria_id,
        data,
        unidades,
        LAG(unidades, 7) OVER (PARTITION BY estado_id, categoria_id ORDER BY data) AS naive_sazonal,
        AVG(unidades) OVER (
            PARTITION BY estado_id, categoria_id ORDER BY data ROWS BETWEEN 28 PRECEDING AND 1 PRECEDING
        ) AS media_28d
    FROM {EC}
),

erros AS (
    SELECT
        estado_id,
        categoria_id,
        AVG(ABS(unidades - naive_sazonal)) AS mae_naive_sazonal,
        AVG(ABS(unidades - media_28d)) AS mae_media_28d,
        AVG(ABS(unidades - naive_sazonal) / NULLIF(unidades, 0)) AS mape_naive_sazonal,
        AVG(ABS(unidades - media_28d) / NULLIF(unidades, 0)) AS mape_media_28d
    FROM previsoes
    WHERE data BETWEEN DATE'2016-04-25' AND DATE'2016-05-22'
    GROUP BY estado_id, categoria_id
)

SELECT
    estado_id,
    categoria_id,
    ROUND(mae_naive_sazonal, 1) AS mae_naive_sazonal,
    ROUND(mae_media_28d, 1) AS mae_media_28d,
    ROUND(mape_naive_sazonal, 4) AS mape_naive_sazonal,
    ROUND(mape_media_28d, 4) AS mape_media_28d,
    CASE WHEN mae_naive_sazonal < mae_media_28d THEN 'naive sazonal' ELSE 'média 28 dias' END AS vencedor
FROM erros
ORDER BY estado_id, categoria_id"""),
]

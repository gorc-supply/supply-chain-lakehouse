-- Total diário por estado e categoria, com o calendário (eventos, SNAP, dia da semana).
-- Base comum dos marts de sazonalidade, eventos e SNAP: poucos milhares de linhas em vez de milhões.
WITH vendas AS (
    SELECT
        estado_id,
        categoria_id,
        data,
        unidades,
        receita
    FROM {{ ref('fct_vendas_diarias') }}
    WHERE NOT antes_lancamento
),

totais AS (
    SELECT
        estado_id,
        categoria_id,
        data,
        SUM(unidades) AS unidades,
        CAST(SUM(receita) AS DECIMAL(16, 2)) AS receita,
        COUNT(*) AS series_ativas
    FROM vendas
    GROUP BY estado_id, categoria_id, data
),

calendario AS (
    SELECT * FROM {{ ref('dim_calendario') }}
)

SELECT
    totais.estado_id,
    totais.categoria_id,
    totais.data,
    totais.unidades,
    totais.receita,
    totais.series_ativas,
    calendario.semana_walmart,
    calendario.dia_semana_nome,
    calendario.ordem_dia_semana,
    calendario.mes,
    calendario.ano,
    calendario.tem_evento,
    calendario.evento_nome_1,
    calendario.evento_tipo_1,
    calendario.evento_nome_2,
    calendario.evento_tipo_2,
    CASE totais.estado_id
        WHEN 'CA' THEN calendario.snap_ca
        WHEN 'TX' THEN calendario.snap_tx
        WHEN 'WI' THEN calendario.snap_wi
    END AS snap_ativo,
    -- Loja fechada (o Natal no M5): venda total zero no estado inteiro naquele dia
    SUM(totais.unidades) OVER (PARTITION BY totais.estado_id, totais.data) = 0 AS loja_fechada
FROM totais
INNER JOIN calendario
    ON totais.data = calendario.data

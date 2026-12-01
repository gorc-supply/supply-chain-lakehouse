-- 12 · ROWS contra RANGE quando falta dia (avançado)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- Mesma média, dois frames. Sem o Natal, ROWS pega 28 linhas (29 dias de calendário) e RANGE pega 27 linhas (28 dias).
WITH loja_dia AS (
    SELECT
        data,
        SUM(unidades) AS unidades
    FROM workspace.m5_marts.fct_vendas_diarias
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
ORDER BY data

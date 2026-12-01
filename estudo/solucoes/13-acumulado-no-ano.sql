-- 13 · Acumulado do ano e quanto do ano já foi vendido (avançado)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- Acumulado e total na mesma partição; a sem ORDER BY enxerga a partição inteira.
WITH por_mes AS (
    SELECT
        categoria_id,
        MONTH(data) AS mes,
        SUM(unidades) AS unidades
    FROM workspace.m5_marts.fct_vendas_diarias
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
ORDER BY categoria_id, mes

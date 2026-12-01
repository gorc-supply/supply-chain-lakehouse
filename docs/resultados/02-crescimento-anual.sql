-- Unidades por ano completo (2012 a 2015; 2011 e 2016 são parciais) e crescimento contra o ano anterior.
WITH por_ano AS (
    SELECT
        YEAR(data) AS ano,
        categoria_id,
        SUM(unidades) AS unidades
    FROM workspace.m5_marts.fct_vendas_diarias
    WHERE YEAR(data) BETWEEN 2012 AND 2015
    GROUP BY YEAR(data), categoria_id
)

SELECT
    ano,
    categoria_id,
    unidades,
    ROUND(unidades / LAG(unidades) OVER (PARTITION BY categoria_id ORDER BY ano) - 1, 4) AS crescimento
FROM por_ano
ORDER BY categoria_id, ano

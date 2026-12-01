-- 10 · Unidades por categoria em colunas por ano (intermediário)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- PIVOT: a subconsulta entrega só categoria, ano e unidades; o PIVOT agrupa pelo que sobra (categoria).
SELECT *
FROM (
    SELECT
        categoria_id,
        YEAR(data) AS ano,
        unidades
    FROM workspace.m5_marts.fct_vendas_diarias
)
PIVOT (
    SUM(unidades)
    FOR ano IN (2011 AS a2011, 2012 AS a2012, 2013 AS a2013, 2014 AS a2014, 2015 AS a2015, 2016 AS a2016)
)
ORDER BY categoria_id

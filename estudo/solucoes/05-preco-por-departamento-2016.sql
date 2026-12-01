-- 05 · Preço médio por departamento em 2016 (intermediário)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- Join com uma lista de semanas (DISTINCT) para não multiplicar linhas: o calendário tem 7 dias por semana.
WITH semanas_2016 AS (
    SELECT DISTINCT semana_walmart
    FROM workspace.m5_marts.dim_calendario
    WHERE YEAR(data_inicio_semana_walmart) = 2016
)

SELECT
    itens.departamento_id,
    ROUND(AVG(precos.preco_venda), 2) AS preco_medio,
    MIN(precos.preco_venda) AS preco_min,
    MAX(precos.preco_venda) AS preco_max,
    COUNT(DISTINCT precos.item_id) AS itens
FROM workspace.m5_staging.stg_m5__precos AS precos
INNER JOIN semanas_2016
    ON precos.semana_walmart = semanas_2016.semana_walmart
INNER JOIN workspace.m5_marts.dim_item AS itens
    ON precos.item_id = itens.item_id
GROUP BY itens.departamento_id
ORDER BY itens.departamento_id

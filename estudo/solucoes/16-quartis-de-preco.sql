-- 16 · Quartis de preço dentro de cada categoria (avançado)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- NTILE divide a lista ordenada em 4 grupos de tamanho quase igual.
WITH semanas_2015 AS (
    SELECT DISTINCT semana_walmart
    FROM workspace.m5_marts.dim_calendario
    WHERE YEAR(data_inicio_semana_walmart) = 2015
),

preco_por_item AS (
    SELECT
        itens.categoria_id,
        precos.item_id,
        AVG(precos.preco_venda) AS preco_medio
    FROM workspace.m5_staging.stg_m5__precos AS precos
    INNER JOIN semanas_2015
        ON precos.semana_walmart = semanas_2015.semana_walmart
    INNER JOIN workspace.m5_marts.dim_item AS itens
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
ORDER BY categoria_id, quartil

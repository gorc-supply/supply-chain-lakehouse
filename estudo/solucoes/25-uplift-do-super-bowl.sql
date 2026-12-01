-- 25 · Uplift do Super Bowl, ano a ano (desafio)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- A window precisa ver as semanas anteriores; o filtro do evento vem depois.
WITH base AS (
    SELECT
        data,
        evento_nome_1,
        unidades,
        AVG(CASE WHEN NOT tem_evento THEN unidades END) OVER (
            PARTITION BY dia_semana_nome ORDER BY data ROWS BETWEEN 4 PRECEDING AND 1 PRECEDING
        ) AS base_recalculada
    FROM workspace.m5_intermediate.int_m5__vendas_diarias_estado_categoria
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
ORDER BY base.data

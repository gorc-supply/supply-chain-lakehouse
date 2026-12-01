-- 07 · Variação contra a semana anterior por categoria (intermediário)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- Agrega por categoria e semana, aplica LAG e só depois filtra as 8 últimas (QUALIFY com ranking decrescente).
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
ORDER BY categoria_id, semana_walmart

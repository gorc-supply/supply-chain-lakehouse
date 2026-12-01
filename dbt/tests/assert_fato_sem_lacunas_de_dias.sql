-- Regra: cada série tem um registro por dia, sem buracos, do primeiro ao último dia carregado. Pega erro de
-- incremental (dias pulados ou duplicados entre o build completo e o incremental).
SELECT
    serie_id,
    MIN(data) AS primeiro_dia,
    MAX(data) AS ultimo_dia,
    COUNT(*) AS dias_carregados,
    DATEDIFF(MAX(data), MIN(data)) + 1 AS dias_esperados
FROM {{ ref('fct_vendas_diarias') }}
GROUP BY serie_id
HAVING COUNT(*) != DATEDIFF(MAX(data), MIN(data)) + 1

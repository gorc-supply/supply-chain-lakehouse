-- 17 · UNPIVOT das flags de SNAP (avançado)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- UNPIVOT: três colunas viram duas (estado, snap), com uma linha por estado.
SELECT
    estado,
    month AS mes,
    COUNT_IF(snap = 1) AS dias_snap
FROM (
    SELECT month, year, snap_CA, snap_TX, snap_WI
    FROM workspace.m5_raw.calendar
)
UNPIVOT (snap FOR estado IN (snap_CA AS CA, snap_TX AS TX, snap_WI AS WI))
WHERE year = 2015
GROUP BY estado, month
ORDER BY estado, mes

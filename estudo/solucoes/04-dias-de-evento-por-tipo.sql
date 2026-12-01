-- 04 · Dias de evento por tipo e ano (intermediário)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- Agregação condicional: uma coluna por tipo, contando o dia se qualquer um dos dois eventos for daquele tipo.
SELECT
    ano,
    COUNT(*) FILTER (WHERE 'Sporting' IN (evento_tipo_1, evento_tipo_2)) AS sporting,
    COUNT(*) FILTER (WHERE 'Cultural' IN (evento_tipo_1, evento_tipo_2)) AS cultural,
    COUNT(*) FILTER (WHERE 'National' IN (evento_tipo_1, evento_tipo_2)) AS national,
    COUNT(*) FILTER (WHERE 'Religious' IN (evento_tipo_1, evento_tipo_2)) AS religious
FROM workspace.m5_marts.dim_calendario
GROUP BY ano
ORDER BY ano

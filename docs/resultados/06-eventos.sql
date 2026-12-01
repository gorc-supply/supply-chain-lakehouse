-- Uplift médio por evento (média das ocorrências 2011-2016 e das 3 categorias), do maior ao menor.
SELECT
    evento_nome,
    evento_tipo,
    COUNT(*) AS ocorrencias_categoria,
    ROUND(AVG(uplift_pct), 4) AS uplift_medio,
    ROUND(MIN(uplift_pct), 4) AS uplift_min,
    ROUND(MAX(uplift_pct), 4) AS uplift_max
FROM workspace.m5_marts.mart_uplift_eventos
GROUP BY evento_nome, evento_tipo
ORDER BY uplift_medio DESC

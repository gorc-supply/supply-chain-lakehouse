-- 18 · Venda nos 3 dias antes e depois de cada evento (avançado)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- Join por intervalo (non-equi join): cada evento casa com os 3 dias antes e os 3 depois; CASE separa os lados.
WITH eventos AS (
    SELECT data, evento_nome_1
    FROM workspace.m5_marts.dim_calendario
    WHERE tem_evento AND YEAR(data) = 2015
),

vendas AS (
    SELECT data, unidades
    FROM workspace.m5_intermediate.int_m5__vendas_diarias_estado_categoria
    WHERE estado_id = 'CA' AND categoria_id = 'FOODS'
)

SELECT
    eventos.data,
    eventos.evento_nome_1,
    ROUND(AVG(CASE WHEN vendas.data < eventos.data THEN vendas.unidades END), 0) AS media_3_dias_antes,
    ROUND(AVG(CASE WHEN vendas.data > eventos.data THEN vendas.unidades END), 0) AS media_3_dias_depois
FROM eventos
INNER JOIN vendas
    ON vendas.data BETWEEN DATE_SUB(eventos.data, 3) AND DATE_ADD(eventos.data, 3)
    AND vendas.data != eventos.data
GROUP BY eventos.data, eventos.evento_nome_1
ORDER BY eventos.data

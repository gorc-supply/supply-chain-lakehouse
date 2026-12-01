-- 21 · Dias até a próxima venda com LEAD (avançado)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- LEAD olha a linha seguinte; com o filtro unidades > 0 antes, a 'seguinte' é a próxima venda.
WITH proxima AS (
    SELECT
        categoria_id,
        serie_id,
        data,
        LEAD(data) OVER (PARTITION BY serie_id ORDER BY data) AS proxima_venda
    FROM workspace.m5_marts.fct_vendas_diarias
    WHERE loja_id = 'CA_1' AND unidades > 0
)

SELECT
    categoria_id,
    ROUND(AVG(DATEDIFF(proxima_venda, data)), 2) AS intervalo_medio_dias,
    MAX(DATEDIFF(proxima_venda, data)) AS intervalo_maximo_dias,
    COUNT(*) AS vendas
FROM proxima
WHERE proxima_venda IS NOT NULL
GROUP BY categoria_id
ORDER BY categoria_id

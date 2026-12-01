-- 22 · Mediana e percentis de preço por departamento (avançado)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- PERCENTILE_CONT interpola entre os dois valores do meio quando a contagem é par.
SELECT
    itens.departamento_id,
    ROUND(PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY precos.preco_venda), 2) AS p25,
    ROUND(PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY precos.preco_venda), 2) AS mediana,
    ROUND(PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY precos.preco_venda), 2) AS p75,
    COUNT(*) AS precos
FROM workspace.m5_staging.stg_m5__precos AS precos
INNER JOIN workspace.m5_marts.dim_item AS itens
    ON precos.item_id = itens.item_id
WHERE precos.semana_walmart = (SELECT MAX(semana_walmart) FROM workspace.m5_staging.stg_m5__precos)
GROUP BY itens.departamento_id
ORDER BY itens.departamento_id

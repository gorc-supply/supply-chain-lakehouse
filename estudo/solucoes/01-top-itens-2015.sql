-- 01 · Os 10 itens que mais venderam em 2015 (intermediário)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- Agregação simples: filtra o ano, soma por item, ordena e corta em 10.
SELECT
    item_id,
    SUM(unidades) AS unidades_2015
FROM workspace.m5_marts.fct_vendas_diarias
WHERE YEAR(data) = 2015
GROUP BY item_id
ORDER BY unidades_2015 DESC
LIMIT 10

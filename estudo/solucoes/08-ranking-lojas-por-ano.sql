-- 08 · Ranking das lojas por receita em cada ano (intermediário)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- RANK por ano sobre a receita agregada.
SELECT
    YEAR(data) AS ano,
    loja_id,
    ROUND(SUM(receita), 2) AS receita,
    RANK() OVER (PARTITION BY YEAR(data) ORDER BY SUM(receita) DESC) AS posicao
FROM workspace.m5_marts.fct_vendas_diarias
GROUP BY YEAR(data), loja_id
ORDER BY ano, posicao

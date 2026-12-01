-- 14 · Top 3 itens por departamento em cada loja (avançado)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- Top-N por grupo com QUALIFY; o item_id no ORDER BY desempata de forma determinística.
SELECT
    loja_id,
    departamento_id,
    ROW_NUMBER() OVER (PARTITION BY loja_id, departamento_id ORDER BY SUM(unidades) DESC, item_id) AS posicao,
    item_id,
    SUM(unidades) AS unidades
FROM workspace.m5_marts.fct_vendas_diarias
WHERE YEAR(data) = 2015
GROUP BY loja_id, departamento_id, item_id
QUALIFY posicao <= 3
ORDER BY loja_id, departamento_id, posicao

-- 20 · Corrija a consulta: a receita está inflada (avançado)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- O erro: o join não usa a semana, então cada dia de venda casa com TODAS as semanas de preço do item na loja
-- (fan-out: 436.007 linhas do fato viram 99.872.916, ~229 por dia) e o SUM soma a venda do dia uma vez para cada semana de preço.
-- Correção: juntar também pela semana Walmart. A coluna receita do fato serve de prova.
SELECT
    vendas.item_id,
    ROUND(SUM(vendas.unidades * precos.preco_venda), 2) AS receita_2016,
    ROUND(SUM(vendas.receita), 2) AS receita_2016_pelo_fato
FROM workspace.m5_marts.fct_vendas_diarias AS vendas
INNER JOIN workspace.m5_staging.stg_m5__precos AS precos
    ON vendas.item_id = precos.item_id
    AND vendas.loja_id = precos.loja_id
    AND vendas.semana_walmart = precos.semana_walmart
WHERE vendas.loja_id = 'CA_1' AND YEAR(vendas.data) = 2016
GROUP BY vendas.item_id
ORDER BY receita_2016 DESC

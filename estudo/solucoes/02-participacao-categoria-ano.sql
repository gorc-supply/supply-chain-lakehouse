-- 02 · Participação de cada categoria na receita do ano (intermediário)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- Window sobre agregação: SUM(SUM(receita)) OVER (...) soma as receitas já agregadas do mesmo ano.
SELECT
    YEAR(data) AS ano,
    categoria_id,
    SUM(receita) AS receita,
    ROUND(SUM(receita) / SUM(SUM(receita)) OVER (PARTITION BY YEAR(data)), 4) AS participacao_no_ano
FROM workspace.m5_marts.fct_vendas_diarias
GROUP BY YEAR(data), categoria_id
ORDER BY ano, receita DESC

-- Tamanho do recorte usado e volume por categoria (fato diário, a partir da primeira venda de cada série).
SELECT
    categoria_id,
    COUNT(DISTINCT serie_id) AS series,
    COUNT(DISTINCT loja_id) AS lojas,
    MIN(data) AS primeiro_dia,
    MAX(data) AS ultimo_dia,
    SUM(unidades) AS unidades,
    ROUND(SUM(unidades) / SUM(SUM(unidades)) OVER (), 4) AS participacao_unidades,
    ROUND(SUM(receita), 2) AS receita,
    ROUND(SUM(receita) / SUM(SUM(receita)) OVER (), 4) AS participacao_receita
FROM workspace.m5_marts.fct_vendas_diarias
WHERE NOT antes_lancamento
GROUP BY categoria_id
ORDER BY unidades DESC

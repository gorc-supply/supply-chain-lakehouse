-- 28 · Elasticidade por faixa de variação de preço (desafio)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- Buckets com CASE; a coluna ordem evita ordenar as faixas em ordem alfabética.
WITH faixas AS (
    SELECT
        variacao_volume_pct,
        elasticidade_arco,
        CASE
            WHEN variacao_preco_pct <= -0.20 THEN '1. até -20%'
            WHEN variacao_preco_pct <= -0.10 THEN '2. -20% a -10%'
            WHEN variacao_preco_pct < 0 THEN '3. -10% a -5%'
            WHEN variacao_preco_pct < 0.10 THEN '4. +5% a +10%'
            WHEN variacao_preco_pct < 0.20 THEN '5. +10% a +20%'
            ELSE '6. acima de +20%'
        END AS faixa
    FROM workspace.m5_marts.mart_preco_volume
    WHERE elasticidade_arco IS NOT NULL
)

SELECT
    faixa,
    CAST(LEFT(faixa, 1) AS INT) AS ordem,
    COUNT(*) AS mudancas,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY variacao_volume_pct), 4) AS variacao_volume_mediana,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY elasticidade_arco), 4) AS elasticidade_mediana
FROM faixas
GROUP BY faixa
ORDER BY ordem

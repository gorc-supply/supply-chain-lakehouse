-- Mudanças de preço de pelo menos 5% e a elasticidade de arco aproximada, por categoria e direção.
-- Mediana (percentile_cont) porque a elasticidade tem cauda longa.
SELECT
    categoria_id,
    direcao_preco,
    COUNT(*) AS mudancas,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY variacao_preco_pct), 4) AS variacao_preco_mediana,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY variacao_volume_pct), 4) AS variacao_volume_mediana,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY elasticidade_arco), 4) AS elasticidade_mediana
FROM workspace.m5_marts.mart_preco_volume
WHERE elasticidade_arco IS NOT NULL
GROUP BY categoria_id, direcao_preco
ORDER BY categoria_id, direcao_preco

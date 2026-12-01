-- Regra: nenhuma venda negativa e nenhum preço menor ou igual a zero no fato e nos preços do staging.
SELECT
    'fct_vendas_diarias' AS origem,
    serie_id,
    CAST(data AS STRING) AS chave,
    unidades,
    preco_venda
FROM {{ ref('fct_vendas_diarias') }}
WHERE unidades < 0 OR preco_venda <= 0

UNION ALL

SELECT
    'stg_m5__precos' AS origem,
    CONCAT(item_id, '_', loja_id) AS serie_id,
    CAST(semana_walmart AS STRING) AS chave,
    NULL AS unidades,
    preco_venda
FROM {{ ref('stg_m5__precos') }}
WHERE preco_venda <= 0

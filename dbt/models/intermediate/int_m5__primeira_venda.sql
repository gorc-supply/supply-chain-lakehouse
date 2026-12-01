-- Primeira e última venda (unidades > 0) de cada série. Antes da primeira venda o item provavelmente ainda não
-- estava na loja: esses zeros não são "demanda zero" e distorcem ADI, CV e médias se ficarem na conta.
WITH vendas AS (
    SELECT
        serie_id,
        item_id,
        loja_id,
        data,
        unidades
    FROM {{ ref('stg_m5__vendas') }}
),

vendas_positivas AS (
    SELECT
        serie_id,
        item_id,
        loja_id,
        data
    FROM vendas
    WHERE unidades > 0
)

SELECT
    serie_id,
    item_id,
    loja_id,
    MIN(data) AS data_primeira_venda,
    MAX(data) AS data_ultima_venda,
    COUNT(*) AS dias_com_venda
FROM vendas_positivas
GROUP BY serie_id, item_id, loja_id

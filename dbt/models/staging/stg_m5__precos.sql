-- Preço de venda semanal por loja e item, já no recorte de estados/lojas (ADR-001).
WITH precos_raw AS (
    SELECT * FROM {{ source('m5_raw', 'sell_prices') }}
),

precos_tipados AS (
    SELECT
        CAST(store_id AS STRING) AS loja_id,
        SPLIT_PART(CAST(store_id AS STRING), '_', 1) AS estado_id,
        CAST(item_id AS STRING) AS item_id,
        CAST(wm_yr_wk AS INT) AS semana_walmart,
        CAST(sell_price AS DECIMAL(10, 2)) AS preco_venda
    FROM precos_raw
)

SELECT *
FROM precos_tipados
WHERE {{ filtro_recorte_m5(coluna_estado='estado_id', coluna_loja='loja_id') }}

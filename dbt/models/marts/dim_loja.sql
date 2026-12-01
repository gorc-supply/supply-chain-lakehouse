-- Dimensão de lojas: um registro por loja do recorte, com o estado.
WITH lojas AS (
    SELECT DISTINCT
        loja_id,
        estado_id
    FROM {{ ref('stg_m5__vendas') }}
)

SELECT
    loja_id,
    estado_id,
    CASE estado_id
        WHEN 'CA' THEN 'California'
        WHEN 'TX' THEN 'Texas'
        WHEN 'WI' THEN 'Wisconsin'
    END AS estado_nome
FROM lojas

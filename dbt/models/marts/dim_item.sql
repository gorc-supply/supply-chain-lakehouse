-- Dimensão de itens: um registro por item, com departamento e categoria.
WITH itens AS (
    SELECT DISTINCT
        item_id,
        departamento_id,
        categoria_id
    FROM {{ ref('stg_m5__vendas') }}
)

SELECT
    item_id,
    departamento_id,
    categoria_id,
    CAST(SPLIT_PART(departamento_id, '_', 2) AS INT) AS numero_departamento
FROM itens

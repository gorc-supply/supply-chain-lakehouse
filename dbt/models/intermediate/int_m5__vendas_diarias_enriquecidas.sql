{{ config(materialized='view') }}
-- Vendas diárias + preço da semana + eventos do dia + SNAP do estado da loja + marca de "antes do lançamento".
-- É view: quem materializa é o fct_vendas_diarias (incremental), para não guardar 24 milhões de linhas duas vezes.
WITH vendas AS (
    SELECT * FROM {{ ref('stg_m5__vendas') }}
),

calendario AS (
    SELECT * FROM {{ ref('stg_m5__calendario') }}
),

precos AS (
    SELECT * FROM {{ ref('stg_m5__precos') }}
),

primeira_venda AS (
    SELECT
        serie_id,
        data_primeira_venda
    FROM {{ ref('int_m5__primeira_venda') }}
)

SELECT
    vendas.serie_id,
    vendas.item_id,
    vendas.departamento_id,
    vendas.categoria_id,
    vendas.loja_id,
    vendas.estado_id,
    vendas.data,
    calendario.dia_m5,
    calendario.semana_walmart,
    calendario.dia_semana_m5,
    calendario.dia_semana_nome,
    calendario.mes,
    calendario.ano,
    vendas.unidades,
    precos.preco_venda,
    CAST(vendas.unidades * precos.preco_venda AS DECIMAL(14, 2)) AS receita,
    calendario.tem_evento,
    calendario.evento_nome_1,
    calendario.evento_tipo_1,
    calendario.evento_nome_2,
    calendario.evento_tipo_2,
    CASE vendas.estado_id
        WHEN 'CA' THEN calendario.snap_ca
        WHEN 'TX' THEN calendario.snap_tx
        WHEN 'WI' THEN calendario.snap_wi
    END AS snap_ativo,
    -- Série sem nenhuma venda no período inteiro também conta como "antes do lançamento" em todos os dias.
    COALESCE(vendas.data < primeira_venda.data_primeira_venda, TRUE) AS antes_lancamento
FROM vendas
INNER JOIN calendario
    ON vendas.data = calendario.data
LEFT JOIN precos
    ON
        vendas.loja_id = precos.loja_id
        AND vendas.item_id = precos.item_id
        AND calendario.semana_walmart = precos.semana_walmart
LEFT JOIN primeira_venda
    ON vendas.serie_id = primeira_venda.serie_id

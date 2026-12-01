{{ config(materialized='view') }}
-- Entrada do Forecast Lab (contrato em docs/contrato-forecast-lab.md).
-- Grão: série (item × loja) × dia. Chave: (item_id, loja_id, data). View sobre o fato incremental: não duplica
-- os dados e sempre reflete a última carga. Inclui os dias antes do lançamento, marcados, para o consumidor decidir.
WITH fato AS (
    SELECT * FROM {{ ref('fct_vendas_diarias') }}
),

calendario AS (
    SELECT * FROM {{ ref('dim_calendario') }}
)

SELECT
    fato.serie_id,
    fato.item_id,
    fato.departamento_id,
    fato.categoria_id,
    fato.loja_id,
    fato.estado_id,
    fato.data,
    fato.unidades,
    fato.preco_venda,
    fato.tem_evento,
    fato.evento_nome_1,
    fato.evento_tipo_1,
    fato.evento_nome_2,
    fato.evento_tipo_2,
    fato.snap_ativo,
    calendario.dia_semana_m5,
    calendario.dia_semana_nome,
    calendario.mes,
    calendario.ano,
    fato.semana_walmart,
    fato.antes_lancamento
FROM fato
INNER JOIN calendario
    ON fato.data = calendario.data

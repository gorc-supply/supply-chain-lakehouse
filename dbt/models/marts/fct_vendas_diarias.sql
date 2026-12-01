{{
    config(
        materialized='incremental',
        incremental_strategy='merge',
        unique_key=['item_id', 'loja_id', 'data'],
        liquid_clustered_by=['loja_id', 'data'],
        on_schema_change='append_new_columns'
    )
}}
-- Fato de vendas diárias por item, loja e dia. Incremental (merge): numa execução incremental só entram os dias
-- depois do último dia já carregado. Demonstração com os dois arquivos do M5: build completo com
-- m5_fonte_vendas = validation (até 24/04/2016) e depois incremental com evaluation (+28 dias).
WITH vendas_enriquecidas AS (
    SELECT * FROM {{ ref('int_m5__vendas_diarias_enriquecidas') }}
    {% if is_incremental() %}
    WHERE data > (SELECT MAX(fato_atual.data) FROM {{ this }} AS fato_atual)
    {% endif %}
)

SELECT
    serie_id,
    item_id,
    departamento_id,
    categoria_id,
    loja_id,
    estado_id,
    data,
    semana_walmart,
    unidades,
    preco_venda,
    receita,
    tem_evento,
    evento_nome_1,
    evento_tipo_1,
    evento_nome_2,
    evento_tipo_2,
    snap_ativo,
    antes_lancamento,
    CURRENT_TIMESTAMP() AS _carregado_em
FROM vendas_enriquecidas

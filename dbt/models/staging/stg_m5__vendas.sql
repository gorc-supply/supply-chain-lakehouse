{#-
    Vendas diárias em formato longo: uma linha por item, loja e dia.
    1. escolhe o arquivo de vendas pela var m5_fonte_vendas (validation até d_1913, evaluation até d_1941);
    2. aplica o recorte de estados/lojas ANTES do unpivot (corta ~60% das linhas no padrão CA);
    3. UNPIVOT das colunas d_* geradas pela macro colunas_dias_m5 a partir das colunas reais da tabela;
    4. troca d_N pela data do calendário.
-#}
{%- set fonte = var('m5_fonte_vendas') -%}
{%- if fonte not in ['validation', 'evaluation'] -%}
{{ exceptions.raise_compiler_error("var m5_fonte_vendas deve ser 'validation' ou 'evaluation', veio: " ~ fonte) }}
{%- endif -%}
{%- set relacao_vendas = source('m5_raw', 'sales_train_' ~ fonte) -%}

WITH vendas_largas_no_recorte AS (
    SELECT
        item_id,
        dept_id,
        cat_id,
        store_id,
        state_id,
        {{ colunas_dias_m5(relacao_vendas) | join(', ') }}
    FROM {{ relacao_vendas }}
    WHERE {{ filtro_recorte_m5() }}
),

vendas_longas AS (
    SELECT
        item_id,
        dept_id,
        cat_id,
        store_id,
        state_id,
        dia_m5,
        unidades
    FROM vendas_largas_no_recorte
        {{ unpivot_dias_m5(relacao_vendas) }}
),

calendario AS (
    SELECT
        dia_m5,
        data
    FROM {{ ref('stg_m5__calendario') }}
)

SELECT
    CONCAT(vendas_longas.item_id, '_', vendas_longas.store_id) AS serie_id,
    CAST(vendas_longas.item_id AS STRING) AS item_id,
    CAST(vendas_longas.dept_id AS STRING) AS departamento_id,
    CAST(vendas_longas.cat_id AS STRING) AS categoria_id,
    CAST(vendas_longas.store_id AS STRING) AS loja_id,
    CAST(vendas_longas.state_id AS STRING) AS estado_id,
    vendas_longas.dia_m5,
    calendario.data,
    CAST(vendas_longas.unidades AS INT) AS unidades
FROM vendas_longas
INNER JOIN calendario
    ON vendas_longas.dia_m5 = calendario.dia_m5

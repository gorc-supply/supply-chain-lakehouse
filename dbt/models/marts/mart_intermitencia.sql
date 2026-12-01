-- Pergunta: que padrão de demanda cada série tem (Syntetos-Boylan)?
-- Grão: série (item × loja). Tudo a partir da primeira venda da série (zeros de pré-lançamento ficam fora).
-- Calcula nos dois grãos, diário e semanal; a coluna classe_sb usa o grão da var intermitencia_grao.
WITH diario AS (
    SELECT
        serie_id,
        item_id,
        categoria_id,
        loja_id,
        data,
        unidades
    FROM {{ ref('fct_vendas_diarias') }}
    WHERE NOT antes_lancamento
),

dias_com_venda AS (
    -- intervalo = dias desde a venda não nula anterior da mesma série (LAG só sobre as linhas com venda)
    SELECT
        serie_id,
        unidades,
        DATEDIFF(data, LAG(data) OVER (PARTITION BY serie_id ORDER BY data)) AS intervalo_dias
    FROM diario
    WHERE unidades > 0
),

metricas_diarias AS (
    SELECT
        serie_id,
        COUNT(*) AS dias_com_venda,
        AVG(intervalo_dias) AS adi_diario,
        POWER({{ coef_variacao('unidades') }}, 2) AS cv2_diario,
        AVG(unidades) AS media_unidades_nao_nulas
    FROM dias_com_venda
    GROUP BY serie_id
),

periodo_por_serie AS (
    SELECT
        serie_id,
        item_id,
        categoria_id,
        loja_id,
        MIN(data) AS data_primeira_venda,
        COUNT(*) AS dias_desde_primeira_venda,
        SUM(unidades) AS unidades_total
    FROM diario
    GROUP BY serie_id, item_id, categoria_id, loja_id
),

indice_semanas AS (
    -- posição sequencial de cada semana Walmart, para medir intervalo em semanas
    SELECT
        semana_walmart,
        DENSE_RANK() OVER (ORDER BY semana_walmart) AS indice_semana
    FROM {{ ref('stg_m5__calendario') }}
    GROUP BY semana_walmart
),

semanas_com_venda AS (
    SELECT
        semanas.serie_id,
        semanas.unidades,
        indice_semanas.indice_semana - LAG(indice_semanas.indice_semana) OVER (
            PARTITION BY semanas.serie_id ORDER BY indice_semanas.indice_semana
        ) AS intervalo_semanas
    FROM {{ ref('int_m5__vendas_semanais') }} AS semanas
    INNER JOIN indice_semanas
        ON semanas.semana_walmart = indice_semanas.semana_walmart
    WHERE semanas.unidades > 0
),

metricas_semanais AS (
    SELECT
        serie_id,
        AVG(intervalo_semanas) AS adi_semanal,
        POWER({{ coef_variacao('unidades') }}, 2) AS cv2_semanal
    FROM semanas_com_venda
    GROUP BY serie_id
),

juntas AS (
    SELECT
        periodo_por_serie.*,
        COALESCE(metricas_diarias.dias_com_venda, 0) AS dias_com_venda,
        metricas_diarias.media_unidades_nao_nulas,
        metricas_diarias.adi_diario,
        metricas_diarias.cv2_diario,
        metricas_semanais.adi_semanal,
        metricas_semanais.cv2_semanal
    FROM periodo_por_serie
    LEFT JOIN metricas_diarias
        ON periodo_por_serie.serie_id = metricas_diarias.serie_id
    LEFT JOIN metricas_semanais
        ON periodo_por_serie.serie_id = metricas_semanais.serie_id
),

classificadas AS (
    SELECT
        *,
        {{ classe_syntetos_boylan('adi_diario', 'cv2_diario') }} AS classe_sb_diaria,
        {{ classe_syntetos_boylan('adi_semanal', 'cv2_semanal') }} AS classe_sb_semanal
    FROM juntas
)

SELECT
    serie_id,
    item_id,
    categoria_id,
    loja_id,
    data_primeira_venda,
    dias_desde_primeira_venda,
    dias_com_venda,
    CAST(dias_com_venda / dias_desde_primeira_venda AS DECIMAL(8, 4)) AS pct_dias_com_venda,
    unidades_total,
    CAST(media_unidades_nao_nulas AS DECIMAL(12, 4)) AS media_unidades_nao_nulas,
    CAST(adi_diario AS DECIMAL(12, 4)) AS adi_diario,
    CAST(cv2_diario AS DECIMAL(12, 4)) AS cv2_diario,
    classe_sb_diaria,
    CAST(adi_semanal AS DECIMAL(12, 4)) AS adi_semanal,
    CAST(cv2_semanal AS DECIMAL(12, 4)) AS cv2_semanal,
    classe_sb_semanal,
    '{{ var("intermitencia_grao") }}' AS grao_classe_sb,
    {% if var('intermitencia_grao') == 'semanal' -%}
    classe_sb_semanal
    {%- else -%}
    classe_sb_diaria
    {%- endif %} AS classe_sb
FROM classificadas

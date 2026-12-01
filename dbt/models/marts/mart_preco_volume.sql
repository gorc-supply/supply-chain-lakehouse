-- Pergunta: quando o preço muda, o volume muda junto?
-- Grão: série × semana em que o preço mudou pelo menos var preco_mudanca_minima (padrão 5%) contra a semana anterior.
-- Compara a média semanal de unidades nas N semanas antes (sem a semana da mudança) com as N semanas a partir dela.
-- Elasticidade de arco APROXIMADA: é correlação. Promoção, sazonalidade e lançamento andam junto com o preço.
{%- set n = var('preco_janela_semanas') | int(4) %}
WITH semanas AS (
    SELECT
        serie_id,
        item_id,
        departamento_id,
        categoria_id,
        loja_id,
        estado_id,
        semana_walmart,
        data_inicio_semana,
        dias_na_semana,
        unidades,
        preco_medio
    FROM {{ ref('int_m5__vendas_semanais') }}
),

precos_com_lag AS (
    SELECT
        *,
        LAG(preco_medio) OVER (PARTITION BY serie_id ORDER BY semana_walmart) AS preco_semana_anterior
    FROM semanas
),

janelas AS (
    SELECT
        *,
        AVG(unidades) OVER (
            PARTITION BY serie_id ORDER BY semana_walmart
            ROWS BETWEEN {{ n }} PRECEDING AND 1 PRECEDING
        ) AS media_unidades_antes,
        COUNT(*) OVER (
            PARTITION BY serie_id ORDER BY semana_walmart
            ROWS BETWEEN {{ n }} PRECEDING AND 1 PRECEDING
        ) AS semanas_antes,
        AVG(unidades) OVER (
            PARTITION BY serie_id ORDER BY semana_walmart
            ROWS BETWEEN CURRENT ROW AND {{ n - 1 }} FOLLOWING
        ) AS media_unidades_depois,
        MIN(dias_na_semana) OVER (
            PARTITION BY serie_id ORDER BY semana_walmart
            ROWS BETWEEN CURRENT ROW AND {{ n - 1 }} FOLLOWING
        ) AS menor_semana_depois,
        COUNT(*) OVER (
            PARTITION BY serie_id ORDER BY semana_walmart
            ROWS BETWEEN CURRENT ROW AND {{ n - 1 }} FOLLOWING
        ) AS semanas_depois
    FROM precos_com_lag
),

mudancas_de_preco AS (
    SELECT
        *,
        (preco_medio - preco_semana_anterior) / preco_semana_anterior AS variacao_preco_pct
    FROM janelas
    WHERE
        preco_semana_anterior IS NOT NULL
        AND preco_medio IS NOT NULL
        AND ABS(preco_medio - preco_semana_anterior) / preco_semana_anterior >= {{ var('preco_mudanca_minima') }}
        AND semanas_antes = {{ n }}
        AND semanas_depois = {{ n }}
        AND menor_semana_depois = 7
)

SELECT
    serie_id,
    item_id,
    departamento_id,
    categoria_id,
    loja_id,
    estado_id,
    semana_walmart AS semana_mudanca,
    data_inicio_semana AS data_mudanca,
    preco_semana_anterior AS preco_antes,
    preco_medio AS preco_depois,
    CAST(variacao_preco_pct AS DECIMAL(10, 4)) AS variacao_preco_pct,
    CASE WHEN variacao_preco_pct > 0 THEN 'aumento' ELSE 'reducao' END AS direcao_preco,
    CAST(media_unidades_antes AS DECIMAL(12, 4)) AS media_unidades_antes,
    CAST(media_unidades_depois AS DECIMAL(12, 4)) AS media_unidades_depois,
    CAST(
        (media_unidades_depois - media_unidades_antes) / NULLIF(media_unidades_antes, 0) AS DECIMAL(12, 4)
    ) AS variacao_volume_pct,
    CAST(
        {{ elasticidade_arco('media_unidades_antes', 'media_unidades_depois', 'preco_semana_anterior', 'preco_medio') }}
        AS DECIMAL(12, 4)
    ) AS elasticidade_arco
FROM mudancas_de_preco

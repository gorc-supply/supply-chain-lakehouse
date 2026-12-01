-- Pergunta: como a demanda de cada item e loja evolui semana a semana?
-- Grão: série (item × loja) × semana Walmart, desde a primeira venda da série.
WITH semanas AS (
    SELECT * FROM {{ ref('int_m5__vendas_semanais') }}
),

semanas_com_ano AS (
    -- Ano da semana = ano do sábado que abre a semana (o acumulado reinicia na 1ª semana de cada ano)
    SELECT
        *,
        YEAR(data_inicio_semana) AS ano_semana,
        dias_na_semana = 7 AS semana_completa
    FROM semanas
),

medias_moveis AS (
    SELECT
        *,
        AVG(unidades) OVER (
            PARTITION BY serie_id ORDER BY semana_walmart
            ROWS BETWEEN 3 PRECEDING AND CURRENT ROW
        ) AS media_movel_4s,
        AVG(unidades) OVER (
            PARTITION BY serie_id ORDER BY semana_walmart
            ROWS BETWEEN 12 PRECEDING AND CURRENT ROW
        ) AS media_movel_13s,
        LAG(unidades) OVER (PARTITION BY serie_id ORDER BY semana_walmart) AS unidades_semana_anterior,
        SUM(unidades) OVER (
            PARTITION BY serie_id, ano_semana ORDER BY semana_walmart
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS unidades_acumuladas_ano,
        COUNT(*) OVER (
            PARTITION BY serie_id ORDER BY semana_walmart
            ROWS BETWEEN 12 PRECEDING AND CURRENT ROW
        ) AS semanas_na_janela_13s
    FROM semanas_com_ano
),

ranking_na_categoria AS (
    SELECT
        *,
        DENSE_RANK() OVER (
            PARTITION BY loja_id, categoria_id, semana_walmart ORDER BY unidades DESC
        ) AS ranking_unidades_categoria_loja
    FROM medias_moveis
)

SELECT
    serie_id,
    item_id,
    departamento_id,
    categoria_id,
    loja_id,
    estado_id,
    semana_walmart,
    data_inicio_semana,
    data_fim_semana,
    ano_semana,
    semana_completa,
    unidades,
    receita,
    preco_medio,
    dias_com_venda,
    semana_com_evento,
    CAST(media_movel_4s AS DECIMAL(12, 2)) AS media_movel_4s,
    -- Média de 13 semanas só quando a janela está cheia; antes disso ela é uma média de menos semanas
    CAST(CASE WHEN semanas_na_janela_13s = 13 THEN media_movel_13s END AS DECIMAL(12, 2)) AS media_movel_13s,
    unidades_semana_anterior,
    unidades - unidades_semana_anterior AS variacao_unidades,
    CAST(
        (unidades - unidades_semana_anterior) / NULLIF(unidades_semana_anterior, 0) AS DECIMAL(12, 4)
    ) AS variacao_pct,
    unidades_acumuladas_ano,
    ranking_unidades_categoria_loja
FROM ranking_na_categoria

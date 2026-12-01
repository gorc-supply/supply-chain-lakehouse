-- Versão agregada da demanda semanal para o Power BI (Import): loja × categoria × semana.
-- Mesmas técnicas do mart_demanda_semanal, com poucas milhares de linhas em vez de milhões.
WITH semanas AS (
    SELECT
        loja_id,
        estado_id,
        categoria_id,
        semana_walmart,
        MIN(data_inicio_semana) AS data_inicio_semana,
        MIN(dias_na_semana) = 7 AS semana_completa,
        SUM(unidades) AS unidades,
        CAST(SUM(receita) AS DECIMAL(16, 2)) AS receita,
        COUNT(*) AS series_ativas
    FROM {{ ref('int_m5__vendas_semanais') }}
    GROUP BY loja_id, estado_id, categoria_id, semana_walmart
),

com_janelas AS (
    SELECT
        *,
        AVG(unidades) OVER (
            PARTITION BY loja_id, categoria_id ORDER BY semana_walmart
            ROWS BETWEEN 3 PRECEDING AND CURRENT ROW
        ) AS media_movel_4s,
        AVG(unidades) OVER (
            PARTITION BY loja_id, categoria_id ORDER BY semana_walmart
            ROWS BETWEEN 12 PRECEDING AND CURRENT ROW
        ) AS media_movel_13s,
        LAG(unidades, 52) OVER (PARTITION BY loja_id, categoria_id ORDER BY semana_walmart) AS unidades_ano_anterior
    FROM semanas
)

SELECT
    loja_id,
    estado_id,
    categoria_id,
    semana_walmart,
    data_inicio_semana,
    semana_completa,
    unidades,
    receita,
    series_ativas,
    CAST(media_movel_4s AS DECIMAL(14, 2)) AS media_movel_4s,
    CAST(media_movel_13s AS DECIMAL(14, 2)) AS media_movel_13s,
    unidades_ano_anterior,
    CAST((unidades - unidades_ano_anterior) / NULLIF(unidades_ano_anterior, 0) AS DECIMAL(12, 4)) AS variacao_ano_pct
FROM com_janelas

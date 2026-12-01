-- Calendário do M5: um registro por dia, tipado e com nomes em português.
WITH calendario_raw AS (
    SELECT * FROM {{ source('m5_raw', 'calendar') }}
),

calendario_tipado AS (
    SELECT
        CAST(d AS STRING) AS dia_m5,
        CAST(REPLACE(d, 'd_', '') AS INT) AS numero_dia_m5,
        CAST(`date` AS DATE) AS data,
        CAST(wm_yr_wk AS INT) AS semana_walmart,
        CAST(weekday AS STRING) AS dia_semana_nome,
        CAST(wday AS INT) AS dia_semana_m5,
        CAST(month AS INT) AS mes,
        CAST(year AS INT) AS ano,
        NULLIF(TRIM(event_name_1), '') AS evento_nome_1,
        NULLIF(TRIM(event_type_1), '') AS evento_tipo_1,
        NULLIF(TRIM(event_name_2), '') AS evento_nome_2,
        NULLIF(TRIM(event_type_2), '') AS evento_tipo_2,
        CAST(snap_ca AS INT) = 1 AS snap_ca,
        CAST(snap_tx AS INT) = 1 AS snap_tx,
        CAST(snap_wi AS INT) = 1 AS snap_wi
    FROM calendario_raw
)

SELECT
    *,
    evento_nome_1 IS NOT NULL OR evento_nome_2 IS NOT NULL AS tem_evento
FROM calendario_tipado

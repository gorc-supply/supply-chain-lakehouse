-- Dimensão de calendário: um registro por dia do M5, com a semana Walmart e o início/fim da semana.
WITH calendario AS (
    SELECT * FROM {{ ref('stg_m5__calendario') }}
)

SELECT
    data,
    dia_m5,
    numero_dia_m5,
    semana_walmart,
    MIN(data) OVER (PARTITION BY semana_walmart) AS data_inicio_semana_walmart,
    MAX(data) OVER (PARTITION BY semana_walmart) AS data_fim_semana_walmart,
    dia_semana_m5,
    dia_semana_nome,
    -- Ordem para gráficos começando na segunda-feira (o M5 começa no sábado)
    CASE dia_semana_nome
        WHEN 'Monday' THEN 1 WHEN 'Tuesday' THEN 2 WHEN 'Wednesday' THEN 3 WHEN 'Thursday' THEN 4
        WHEN 'Friday' THEN 5 WHEN 'Saturday' THEN 6 WHEN 'Sunday' THEN 7
    END AS ordem_dia_semana,
    mes,
    ano,
    DATE_TRUNC('MONTH', data) AS mes_inicio,
    tem_evento,
    evento_nome_1,
    evento_tipo_1,
    evento_nome_2,
    evento_tipo_2,
    snap_ca,
    snap_tx,
    snap_wi
FROM calendario

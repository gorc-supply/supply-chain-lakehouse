-- Pergunta: quanto cada evento mexe na demanda?
-- Grão: estado × categoria × dia com evento. Linha de base: média do MESMO dia da semana nas N semanas
-- anteriores (var uplift_semanas_base, padrão 4), usando só os dias sem evento dessa janela.
WITH dias AS (
    SELECT * FROM {{ ref('int_m5__vendas_diarias_estado_categoria') }}
),

linha_de_base AS (
    SELECT
        *,
        AVG(CASE WHEN NOT tem_evento THEN unidades END) OVER (
            PARTITION BY estado_id, categoria_id, dia_semana_nome ORDER BY data
            ROWS BETWEEN {{ var('uplift_semanas_base') | int(4) }} PRECEDING AND 1 PRECEDING
        ) AS unidades_base,
        COUNT(CASE WHEN NOT tem_evento THEN 1 END) OVER (
            PARTITION BY estado_id, categoria_id, dia_semana_nome ORDER BY data
            ROWS BETWEEN {{ var('uplift_semanas_base') | int(4) }} PRECEDING AND 1 PRECEDING
        ) AS dias_na_base
    FROM dias
)

SELECT
    estado_id,
    categoria_id,
    data,
    ano,
    dia_semana_nome,
    evento_nome_1 AS evento_nome,
    evento_tipo_1 AS evento_tipo,
    evento_nome_2 AS evento_nome_secundario,
    snap_ativo,
    loja_fechada,
    unidades,
    CAST(unidades_base AS DECIMAL(14, 2)) AS unidades_base,
    dias_na_base,
    CAST(unidades / NULLIF(unidades_base, 0) - 1 AS DECIMAL(10, 4)) AS uplift_pct
FROM linha_de_base
WHERE
    tem_evento
    AND dias_na_base >= 2

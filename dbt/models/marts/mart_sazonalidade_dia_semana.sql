-- Pergunta: quanto o dia da semana mexe na demanda?
-- Grão: estado × categoria × dia da semana. Índice = média do dia da semana / média de todos os dias.
-- Dias com loja fechada (Natal) ficam fora para não puxar a média para baixo.
WITH dias AS (
    SELECT *
    FROM {{ ref('int_m5__vendas_diarias_estado_categoria') }}
    WHERE NOT loja_fechada
),

media_por_dia_semana AS (
    SELECT
        estado_id,
        categoria_id,
        dia_semana_nome,
        ordem_dia_semana,
        AVG(unidades) AS media_unidades_dia_semana,
        COUNT(*) AS dias_observados
    FROM dias
    GROUP BY estado_id, categoria_id, dia_semana_nome, ordem_dia_semana
),

com_media_geral AS (
    SELECT
        *,
        -- média geral = média das 7 médias (cada dia da semana pesa igual, mesmo com contagens um pouco diferentes)
        AVG(media_unidades_dia_semana) OVER (PARTITION BY estado_id, categoria_id) AS media_unidades_geral
    FROM media_por_dia_semana
)

SELECT
    estado_id,
    categoria_id,
    dia_semana_nome,
    ordem_dia_semana,
    dias_observados,
    CAST(media_unidades_dia_semana AS DECIMAL(14, 2)) AS media_unidades_dia_semana,
    CAST(media_unidades_geral AS DECIMAL(14, 2)) AS media_unidades_geral,
    CAST(media_unidades_dia_semana / media_unidades_geral AS DECIMAL(8, 4)) AS indice_dia_semana,
    RANK() OVER (PARTITION BY estado_id, categoria_id ORDER BY media_unidades_dia_semana DESC) AS ranking_dia_semana
FROM com_media_geral

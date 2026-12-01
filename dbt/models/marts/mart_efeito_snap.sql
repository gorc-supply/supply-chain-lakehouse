-- Pergunta: quanto o SNAP (dias de vale-alimentação) mexe na demanda, por estado e categoria?
-- Compara dias com e sem SNAP DENTRO do mesmo dia da semana e depois faz a média dos 7 efeitos,
-- para o calendário do SNAP não se confundir com o fim de semana. Dias com evento e com loja fechada ficam fora.
WITH dias AS (
    SELECT *
    FROM {{ ref('int_m5__vendas_diarias_estado_categoria') }}
    WHERE NOT tem_evento AND NOT loja_fechada
),

por_dia_semana AS (
    SELECT
        estado_id,
        categoria_id,
        dia_semana_nome,
        AVG(CASE WHEN snap_ativo THEN unidades END) AS media_com_snap,
        AVG(CASE WHEN NOT snap_ativo THEN unidades END) AS media_sem_snap,
        COUNT_IF(snap_ativo) AS dias_com_snap,
        COUNT_IF(NOT snap_ativo) AS dias_sem_snap
    FROM dias
    GROUP BY estado_id, categoria_id, dia_semana_nome
)

SELECT
    estado_id,
    categoria_id,
    SUM(dias_com_snap) AS dias_com_snap,
    SUM(dias_sem_snap) AS dias_sem_snap,
    CAST(AVG(media_com_snap) AS DECIMAL(14, 2)) AS media_diaria_com_snap,
    CAST(AVG(media_sem_snap) AS DECIMAL(14, 2)) AS media_diaria_sem_snap,
    CAST(AVG(media_com_snap / media_sem_snap - 1) AS DECIMAL(10, 4)) AS efeito_snap_pct,
    CAST(MIN(media_com_snap / media_sem_snap - 1) AS DECIMAL(10, 4)) AS efeito_snap_min_dia_semana,
    CAST(MAX(media_com_snap / media_sem_snap - 1) AS DECIMAL(10, 4)) AS efeito_snap_max_dia_semana
FROM por_dia_semana
GROUP BY estado_id, categoria_id

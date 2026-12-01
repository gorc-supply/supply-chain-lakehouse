-- Regra: em cada loja a participação acumulada do ABC termina em 100%, começa acima de zero, nunca diminui
-- e cada série tem exatamente uma classe. Devolve as lojas que quebram alguma dessas condições.
WITH por_loja AS (
    SELECT
        loja_id,
        MAX(participacao_acumulada) AS acumulada_final,
        MIN(participacao_acumulada) AS acumulada_inicial,
        COUNT(*) AS series,
        COUNT(DISTINCT serie_id) AS series_distintas,
        COUNT_IF(classe_abc IS NULL) AS series_sem_classe
    FROM {{ ref('mart_abc_xyz') }}
    GROUP BY loja_id
),

acumulada_decrescente AS (
    SELECT DISTINCT loja_id
    FROM (
        SELECT
            loja_id,
            participacao_acumulada,
            LAG(participacao_acumulada) OVER (
                PARTITION BY loja_id ORDER BY posicao_valor_loja
            ) AS acumulada_anterior
        FROM {{ ref('mart_abc_xyz') }}
    ) AS ordenada
    WHERE participacao_acumulada < acumulada_anterior
)

SELECT
    por_loja.loja_id,
    por_loja.acumulada_final,
    por_loja.acumulada_inicial,
    por_loja.series,
    por_loja.series_distintas,
    por_loja.series_sem_classe,
    acumulada_decrescente.loja_id IS NOT NULL AS tem_acumulada_decrescente
FROM por_loja
LEFT JOIN acumulada_decrescente
    ON por_loja.loja_id = acumulada_decrescente.loja_id
WHERE
    ABS(por_loja.acumulada_final - 1) > 0.000001
    OR por_loja.acumulada_inicial <= 0
    OR por_loja.series != por_loja.series_distintas
    OR por_loja.series_sem_classe > 0
    OR acumulada_decrescente.loja_id IS NOT NULL

-- SIMULADO. O M5 NÃO TEM ESTOQUE. Estoque de segurança teórico por série, só para ilustrar como a classificação
-- de demanda conversa com política de estoque. Premissas (vars): lead time de sim_lead_time_dias dias (padrão 7),
-- nível de serviço com z = sim_nivel_servico_z (padrão 1,65 ≈ 95%), demanda diária desde a primeira venda,
-- lead time sem variabilidade. Fórmula clássica: SS = z × σ_diário × √LT. Para séries lumpy/intermittent essa
-- fórmula (que supõe demanda aproximadamente normal) é inadequada; a coluna sim_formula_adequada marca isso.
WITH demanda AS (
    SELECT
        serie_id,
        AVG(unidades) AS media_diaria,
        STDDEV_POP(unidades) AS desvio_diario
    FROM {{ ref('fct_vendas_diarias') }}
    WHERE NOT antes_lancamento
    GROUP BY serie_id
),

classes AS (
    SELECT
        serie_id,
        item_id,
        categoria_id,
        loja_id,
        classe_sb
    FROM {{ ref('mart_intermitencia') }}
)

SELECT
    classes.serie_id,
    classes.item_id,
    classes.categoria_id,
    classes.loja_id,
    classes.classe_sb,
    {{ var('sim_lead_time_dias') }} AS sim_lead_time_dias,
    {{ var('sim_nivel_servico_z') }} AS sim_nivel_servico_z,
    CAST(demanda.media_diaria AS DECIMAL(12, 4)) AS media_diaria,
    CAST(demanda.desvio_diario AS DECIMAL(12, 4)) AS desvio_diario,
    CAST(
        {{ var('sim_nivel_servico_z') }} * demanda.desvio_diario * SQRT({{ var('sim_lead_time_dias') }})
        AS DECIMAL(12, 2)
    ) AS sim_estoque_seguranca_unidades,
    CAST(
        {{ var('sim_nivel_servico_z') }} * demanda.desvio_diario * SQRT({{ var('sim_lead_time_dias') }})
        / NULLIF(demanda.media_diaria, 0) AS DECIMAL(12, 2)
    ) AS sim_estoque_seguranca_dias,
    classes.classe_sb IN ('smooth', 'erratic') AS sim_formula_adequada
FROM classes
INNER JOIN demanda
    ON classes.serie_id = demanda.serie_id

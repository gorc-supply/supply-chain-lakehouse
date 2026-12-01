-- Pergunta: quais séries concentram valor (ABC) e quais são previsíveis (XYZ)?
-- Grão: série (item × loja). Janela: as últimas N semanas completas (var abc_janela_semanas, padrão 52).
-- O ABC é calculado dentro de cada loja: é a loja (ou o CD que a abastece) que decide política de estoque.
WITH semanas_completas_ordenadas AS (
    -- semana_walmart não é contínua (11152 -> 11201), então "últimas 52" sai de um ranking, não de subtração
    SELECT
        semana_walmart,
        DENSE_RANK() OVER (ORDER BY semana_walmart DESC) AS semanas_atras
    FROM {{ ref('int_m5__vendas_semanais') }}
    WHERE dias_na_semana = 7
    GROUP BY semana_walmart
),

janela AS (
    SELECT semana_walmart
    FROM semanas_completas_ordenadas
    WHERE semanas_atras <= {{ var('abc_janela_semanas') }}
),

semanas_na_janela AS (
    SELECT semanas.*
    FROM {{ ref('int_m5__vendas_semanais') }} AS semanas
    INNER JOIN janela
        ON semanas.semana_walmart = janela.semana_walmart
),

valor_e_variabilidade_por_serie AS (
    SELECT
        serie_id,
        item_id,
        departamento_id,
        categoria_id,
        loja_id,
        estado_id,
        COUNT(*) AS semanas_na_janela,
        SUM(unidades) AS unidades_janela,
        CAST(COALESCE(SUM(receita), 0) AS DECIMAL(16, 2)) AS valor_janela,
        CAST(AVG(unidades) AS DECIMAL(12, 4)) AS media_semanal,
        CAST(STDDEV_POP(unidades) AS DECIMAL(12, 4)) AS desvio_semanal,
        CAST({{ coef_variacao('unidades') }} AS DECIMAL(12, 4)) AS cv_semanal
    FROM semanas_na_janela
    GROUP BY serie_id, item_id, departamento_id, categoria_id, loja_id, estado_id
),

participacao_acumulada AS (
    SELECT
        *,
        valor_janela / SUM(valor_janela) OVER (PARTITION BY loja_id) AS participacao_valor,
        SUM(valor_janela) OVER (
            PARTITION BY loja_id ORDER BY valor_janela DESC, serie_id ASC
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) / SUM(valor_janela) OVER (PARTITION BY loja_id) AS participacao_acumulada,
        ROW_NUMBER() OVER (PARTITION BY loja_id ORDER BY valor_janela DESC, serie_id ASC) AS posicao_valor_loja
    FROM valor_e_variabilidade_por_serie
),

classificado AS (
    SELECT
        *,
        COALESCE(participacao_acumulada - participacao_valor, 0) AS participacao_acumulada_anterior
    FROM participacao_acumulada
)

SELECT
    serie_id,
    item_id,
    departamento_id,
    categoria_id,
    loja_id,
    estado_id,
    semanas_na_janela,
    unidades_janela,
    valor_janela,
    CAST(participacao_valor AS DECIMAL(12, 8)) AS participacao_valor,
    CAST(participacao_acumulada AS DECIMAL(12, 8)) AS participacao_acumulada,
    posicao_valor_loja,
    NTILE(10) OVER (PARTITION BY loja_id ORDER BY valor_janela DESC, serie_id ASC) AS decil_valor_loja,
    media_semanal,
    desvio_semanal,
    cv_semanal,
    {{ classe_abc('participacao_acumulada_anterior') }} AS classe_abc,
    {{ classe_xyz('cv_semanal') }} AS classe_xyz,
    {{ classe_abc('participacao_acumulada_anterior') }} || {{ classe_xyz('cv_semanal') }} AS classe_abc_xyz
FROM classificado

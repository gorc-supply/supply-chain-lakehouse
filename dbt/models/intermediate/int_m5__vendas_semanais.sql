-- Agregação semanal (semana Walmart, sábado a sexta) por série, a partir do fato diário.
-- Só semanas a partir da primeira venda da série (zeros de pré-lançamento ficam fora).
WITH vendas_diarias AS (
    SELECT * FROM {{ ref('fct_vendas_diarias') }}
    WHERE NOT antes_lancamento
)

SELECT
    serie_id,
    item_id,
    departamento_id,
    categoria_id,
    loja_id,
    estado_id,
    semana_walmart,
    MIN(data) AS data_inicio_semana,
    MAX(data) AS data_fim_semana,
    COUNT(*) AS dias_na_semana,
    SUM(unidades) AS unidades,
    CAST(SUM(receita) AS DECIMAL(16, 2)) AS receita,
    CAST(AVG(preco_venda) AS DECIMAL(10, 2)) AS preco_medio,
    COUNT_IF(unidades > 0) AS dias_com_venda,
    MAX(CAST(tem_evento AS INT)) = 1 AS semana_com_evento
FROM vendas_diarias
GROUP BY serie_id, item_id, departamento_id, categoria_id, loja_id, estado_id, semana_walmart

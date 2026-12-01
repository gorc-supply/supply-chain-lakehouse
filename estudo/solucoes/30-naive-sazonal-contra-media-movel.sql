-- 30 · Forecast ingênuo: naive sazonal contra média móvel (desafio)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- Duas previsões sem olhar o futuro: LAG 7 e média dos 28 dias anteriores (frame termina em 1 PRECEDING).
WITH previsoes AS (
    SELECT
        estado_id,
        categoria_id,
        data,
        unidades,
        LAG(unidades, 7) OVER (PARTITION BY estado_id, categoria_id ORDER BY data) AS naive_sazonal,
        AVG(unidades) OVER (
            PARTITION BY estado_id, categoria_id ORDER BY data ROWS BETWEEN 28 PRECEDING AND 1 PRECEDING
        ) AS media_28d
    FROM workspace.m5_intermediate.int_m5__vendas_diarias_estado_categoria
),

erros AS (
    SELECT
        estado_id,
        categoria_id,
        AVG(ABS(unidades - naive_sazonal)) AS mae_naive_sazonal,
        AVG(ABS(unidades - media_28d)) AS mae_media_28d,
        AVG(ABS(unidades - naive_sazonal) / NULLIF(unidades, 0)) AS mape_naive_sazonal,
        AVG(ABS(unidades - media_28d) / NULLIF(unidades, 0)) AS mape_media_28d
    FROM previsoes
    WHERE data BETWEEN DATE'2016-04-25' AND DATE'2016-05-22'
    GROUP BY estado_id, categoria_id
)

SELECT
    estado_id,
    categoria_id,
    ROUND(mae_naive_sazonal, 1) AS mae_naive_sazonal,
    ROUND(mae_media_28d, 1) AS mae_media_28d,
    ROUND(mape_naive_sazonal, 4) AS mape_naive_sazonal,
    ROUND(mape_media_28d, 4) AS mape_media_28d,
    CASE WHEN mae_naive_sazonal < mae_media_28d THEN 'naive sazonal' ELSE 'média 28 dias' END AS vencedor
FROM erros
ORDER BY estado_id, categoria_id

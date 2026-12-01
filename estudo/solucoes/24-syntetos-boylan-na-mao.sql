-- 24 · Syntetos-Boylan de três séries, na mão (desafio)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- Mesma lógica do mart_intermitencia, escrita por extenso.
WITH vendas AS (
    SELECT
        serie_id,
        unidades,
        DATEDIFF(data, LAG(data) OVER (PARTITION BY serie_id ORDER BY data)) AS intervalo
    FROM workspace.m5_marts.fct_vendas_diarias
    WHERE serie_id IN ('FOODS_3_090_CA_1', 'HOBBIES_1_001_CA_1', 'HOUSEHOLD_1_118_TX_2') AND unidades > 0
),

metricas AS (
    SELECT
        serie_id,
        AVG(intervalo) AS adi,
        POWER(STDDEV_POP(unidades) / AVG(unidades), 2) AS cv2
    FROM vendas
    GROUP BY serie_id
)

SELECT
    metricas.serie_id,
    ROUND(metricas.adi, 4) AS adi,
    ROUND(metricas.cv2, 4) AS cv2,
    CASE
        WHEN metricas.adi < 1.32 AND metricas.cv2 < 0.49 THEN 'smooth'
        WHEN metricas.adi < 1.32 THEN 'erratic'
        WHEN metricas.cv2 < 0.49 THEN 'intermittent'
        ELSE 'lumpy'
    END AS classe,
    mart.classe_sb_diaria AS classe_no_mart
FROM metricas
INNER JOIN workspace.m5_marts.mart_intermitencia AS mart
    ON metricas.serie_id = mart.serie_id
ORDER BY metricas.serie_id

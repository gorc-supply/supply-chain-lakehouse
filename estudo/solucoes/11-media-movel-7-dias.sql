-- 11 · Média móvel de 7 dias de uma série (avançado)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- A window roda num período maior (desde 25/12) e o filtro de jan-fev vem depois, para a janela dos primeiros dias estar cheia.
WITH serie AS (
    SELECT
        data,
        unidades,
        AVG(unidades) OVER (ORDER BY data ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS media_movel_7d,
        COUNT(*) OVER (ORDER BY data ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS dias_na_janela
    FROM workspace.m5_marts.fct_vendas_diarias
    WHERE serie_id = 'FOODS_3_090_CA_1' AND data BETWEEN DATE'2015-12-25' AND DATE'2016-02-29'
)

SELECT
    data,
    unidades,
    ROUND(media_movel_7d, 2) AS media_movel_7d,
    dias_na_janela
FROM serie
WHERE data >= DATE'2016-01-01'
ORDER BY data

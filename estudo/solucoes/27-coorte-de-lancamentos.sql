-- 27 · Coorte de lançamentos: como vendem as primeiras 8 semanas (desafio)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- Coorte = trimestre da primeira venda. 31/03/2011 corta quem já estava à venda quando o M5 começa.
WITH semanas_da_serie AS (
    SELECT
        serie_id,
        unidades,
        ROW_NUMBER() OVER (PARTITION BY serie_id ORDER BY semana_walmart) AS semana_de_vida
    FROM workspace.m5_intermediate.int_m5__vendas_semanais
),

coorte AS (
    SELECT
        serie_id,
        CONCAT(YEAR(data_primeira_venda), '-T', QUARTER(data_primeira_venda)) AS trimestre_lancamento
    FROM workspace.m5_intermediate.int_m5__primeira_venda
    WHERE data_primeira_venda > DATE'2011-03-31'
)

SELECT
    coorte.trimestre_lancamento,
    COUNT(DISTINCT coorte.serie_id) AS series,
    ROUND(AVG(semanas_da_serie.unidades), 2) AS media_semanal_8s
FROM coorte
INNER JOIN semanas_da_serie
    ON coorte.serie_id = semanas_da_serie.serie_id
WHERE semanas_da_serie.semana_de_vida <= 8
GROUP BY coorte.trimestre_lancamento
ORDER BY coorte.trimestre_lancamento

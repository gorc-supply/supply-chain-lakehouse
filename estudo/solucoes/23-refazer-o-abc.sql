-- 23 · Refaça o ABC da CA_1 do zero e confira com o mart (desafio)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- Reproduz a lógica do mart sem usar o mart, e só no fim compara.
WITH semanas AS (
    SELECT semana_walmart, DENSE_RANK() OVER (ORDER BY semana_walmart DESC) AS semanas_atras
    FROM workspace.m5_intermediate.int_m5__vendas_semanais
    WHERE dias_na_semana = 7
    GROUP BY semana_walmart
),

valor AS (
    SELECT
        vendas.serie_id,
        COALESCE(SUM(vendas.receita), 0) AS valor
    FROM workspace.m5_intermediate.int_m5__vendas_semanais AS vendas
    INNER JOIN semanas
        ON vendas.semana_walmart = semanas.semana_walmart
    WHERE semanas.semanas_atras <= 52 AND vendas.loja_id = 'CA_1'
    GROUP BY vendas.serie_id
),

acumulado AS (
    SELECT
        serie_id,
        SUM(valor) OVER (ORDER BY valor DESC, serie_id ASC ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING)
        / SUM(valor) OVER () AS acumulado_anterior
    FROM valor
),

recalculado AS (
    SELECT
        serie_id,
        CASE
            WHEN COALESCE(acumulado_anterior, 0) < 0.80 THEN 'A'
            WHEN acumulado_anterior < 0.95 THEN 'B'
            ELSE 'C'
        END AS classe_recalculada
    FROM acumulado
)

SELECT
    mart.classe_abc AS classe_mart,
    recalculado.classe_recalculada,
    COUNT(*) AS series
FROM recalculado
INNER JOIN workspace.m5_marts.mart_abc_xyz AS mart
    ON recalculado.serie_id = mart.serie_id
GROUP BY mart.classe_abc, recalculado.classe_recalculada
ORDER BY classe_mart, classe_recalculada

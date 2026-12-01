-- Regra: a soma das unidades no agregado semanal tem que bater com a soma no fato diário (a partir da
-- primeira venda de cada série). Devolve uma linha se houver diferença.
WITH diario AS (
    SELECT SUM(unidades) AS unidades
    FROM {{ ref('fct_vendas_diarias') }}
    WHERE NOT antes_lancamento
),

semanal AS (
    SELECT SUM(unidades) AS unidades
    FROM {{ ref('int_m5__vendas_semanais') }}
),

demanda_semanal AS (
    SELECT SUM(unidades) AS unidades
    FROM {{ ref('mart_demanda_semanal') }}
)

SELECT
    diario.unidades AS unidades_diario,
    semanal.unidades AS unidades_semanal,
    demanda_semanal.unidades AS unidades_mart_semanal
FROM diario
CROSS JOIN semanal
CROSS JOIN demanda_semanal
WHERE
    diario.unidades != semanal.unidades
    OR diario.unidades != demanda_semanal.unidades

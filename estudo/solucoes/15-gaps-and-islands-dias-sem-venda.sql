-- 15 · Maiores sequências de dias sem venda (gaps and islands) (avançado)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- Gaps and islands: data menos a posição na série dá o mesmo valor para dias consecutivos.
WITH dias_zerados AS (
    SELECT
        serie_id,
        data,
        DATE_SUB(data, CAST(ROW_NUMBER() OVER (PARTITION BY serie_id ORDER BY data) AS INT)) AS ilha
    FROM workspace.m5_marts.fct_vendas_diarias
    WHERE loja_id = 'CA_1' AND NOT antes_lancamento AND unidades = 0
)

SELECT
    serie_id,
    MIN(data) AS inicio,
    MAX(data) AS fim,
    COUNT(*) AS dias
FROM dias_zerados
GROUP BY serie_id, ilha
ORDER BY dias DESC, serie_id
LIMIT 10

-- 26 · Prováveis rupturas em itens de giro alto (desafio)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- Gaps and islands + filtro de giro. 'Provável ruptura' é hipótese; o dado não tem estoque para confirmar.
WITH giro AS (
    SELECT serie_id, categoria_id, AVG(unidades) AS media_diaria
    FROM workspace.m5_marts.fct_vendas_diarias
    WHERE loja_id = 'CA_1' AND NOT antes_lancamento
    GROUP BY serie_id, categoria_id
    HAVING AVG(unidades) >= 5
),

zeros AS (
    SELECT
        fato.serie_id,
        giro.categoria_id,
        fato.data,
        DATE_SUB(fato.data, CAST(ROW_NUMBER() OVER (PARTITION BY fato.serie_id ORDER BY fato.data) AS INT)) AS ilha
    FROM workspace.m5_marts.fct_vendas_diarias AS fato
    INNER JOIN giro
        ON fato.serie_id = giro.serie_id
    WHERE fato.loja_id = 'CA_1' AND NOT fato.antes_lancamento AND fato.unidades = 0
),

sequencias AS (
    SELECT serie_id, categoria_id, ilha, COUNT(*) AS dias
    FROM zeros
    GROUP BY serie_id, categoria_id, ilha
    HAVING COUNT(*) >= 7
)

SELECT
    categoria_id,
    COUNT(*) AS sequencias,
    COUNT(DISTINCT serie_id) AS series_afetadas,
    SUM(dias) AS dias_zerados
FROM sequencias
GROUP BY categoria_id
ORDER BY categoria_id

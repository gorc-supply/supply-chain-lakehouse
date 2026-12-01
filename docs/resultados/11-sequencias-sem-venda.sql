-- Indício de demanda censurada: séries de giro alto (média de 5+ unidades por dia depois do lançamento) que tiveram
-- sequências de 7 ou mais dias seguidos com zero (gaps and islands). Não prova ruptura: o M5 não tem estoque.
WITH giro AS (
    SELECT serie_id
    FROM workspace.m5_marts.fct_vendas_diarias
    WHERE NOT antes_lancamento
    GROUP BY serie_id
    HAVING AVG(unidades) >= 5
),

zeros AS (
    SELECT
        fato.serie_id,
        fato.data,
        DATE_SUB(fato.data, CAST(ROW_NUMBER() OVER (PARTITION BY fato.serie_id ORDER BY fato.data) AS INT)) AS ilha
    FROM workspace.m5_marts.fct_vendas_diarias AS fato
    INNER JOIN giro
        ON fato.serie_id = giro.serie_id
    WHERE NOT fato.antes_lancamento AND fato.unidades = 0
),

sequencias AS (
    SELECT serie_id, ilha, COUNT(*) AS dias
    FROM zeros
    GROUP BY serie_id, ilha
    HAVING COUNT(*) >= 7
)

SELECT
    (SELECT COUNT(*) FROM giro) AS series_giro_alto,
    COUNT(DISTINCT serie_id) AS series_com_sequencia,
    COUNT(*) AS sequencias,
    SUM(dias) AS dias_zerados
FROM sequencias

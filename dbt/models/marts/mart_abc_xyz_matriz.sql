-- Matriz ABC × XYZ por loja com PIVOT: linhas = classe ABC, colunas = classe XYZ.
-- Duas medidas na mesma consulta: quantas séries e que fatia do valor da loja cai em cada célula.
WITH series AS (
    SELECT
        loja_id,
        classe_abc,
        classe_xyz,
        serie_id,
        participacao_valor
    FROM {{ ref('mart_abc_xyz') }}
)

SELECT *
FROM series
    PIVOT (
        COUNT(serie_id) AS series,
        SUM(participacao_valor) AS participacao_valor
        FOR classe_xyz IN ('X' AS x, 'Y' AS y, 'Z' AS z)
    )

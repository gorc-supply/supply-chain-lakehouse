-- Distribuição das classes de Syntetos-Boylan no grão diário e no semanal.
SELECT
    'diario' AS grao,
    classe_sb_diaria AS classe,
    COUNT(*) AS series,
    ROUND(COUNT(*) / SUM(COUNT(*)) OVER (), 4) AS participacao
FROM workspace.m5_marts.mart_intermitencia
GROUP BY classe_sb_diaria

UNION ALL

SELECT
    'semanal' AS grao,
    classe_sb_semanal AS classe,
    COUNT(*) AS series,
    ROUND(COUNT(*) / SUM(COUNT(*)) OVER (), 4) AS participacao
FROM workspace.m5_marts.mart_intermitencia
GROUP BY classe_sb_semanal
ORDER BY grao, series DESC

-- Quantas séries e quanto do valor caem em cada célula ABC × XYZ (todas as lojas do recorte somadas).
SELECT
    classe_abc,
    classe_xyz,
    COUNT(*) AS series,
    ROUND(COUNT(*) / SUM(COUNT(*)) OVER (), 4) AS participacao_series,
    ROUND(SUM(valor_janela) / SUM(SUM(valor_janela)) OVER (), 4) AS participacao_valor
FROM workspace.m5_marts.mart_abc_xyz
GROUP BY classe_abc, classe_xyz
ORDER BY classe_abc, classe_xyz

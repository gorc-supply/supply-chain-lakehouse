-- Cruzamento ABC × Syntetos-Boylan: quanto do valor das séries A está em padrões difíceis (intermittent/lumpy).
SELECT
    abc.classe_abc,
    inter.classe_sb,
    COUNT(*) AS series,
    ROUND(SUM(abc.valor_janela) / SUM(SUM(abc.valor_janela)) OVER (PARTITION BY abc.classe_abc), 4) AS participacao_valor_na_classe_abc
FROM workspace.m5_marts.mart_abc_xyz AS abc
INNER JOIN workspace.m5_marts.mart_intermitencia AS inter
    ON abc.serie_id = inter.serie_id
GROUP BY abc.classe_abc, inter.classe_sb
ORDER BY abc.classe_abc, series DESC

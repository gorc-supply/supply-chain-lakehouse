-- Estado do fct_vendas_diarias: linhas, dias, último dia e lotes de carga (_carregado_em).
-- Rodada duas vezes: depois do build completo com a fonte validation e depois do incremental com evaluation.
SELECT
    DATE_FORMAT(_carregado_em, 'yyyy-MM-dd HH:mm') AS lote_carga,
    COUNT(*) AS linhas,
    COUNT(DISTINCT serie_id) AS series,
    COUNT(DISTINCT data) AS dias,
    MIN(data) AS primeiro_dia,
    MAX(data) AS ultimo_dia
FROM workspace.m5_marts.fct_vendas_diarias
GROUP BY DATE_FORMAT(_carregado_em, 'yyyy-MM-dd HH:mm')
ORDER BY lote_carga

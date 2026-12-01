-- Índice de dia da semana por estado e categoria, e a média dos 3 estados por categoria.
SELECT
    categoria_id,
    dia_semana_nome,
    ordem_dia_semana,
    MAX(CASE WHEN estado_id = 'CA' THEN indice_dia_semana END) AS indice_ca,
    MAX(CASE WHEN estado_id = 'TX' THEN indice_dia_semana END) AS indice_tx,
    MAX(CASE WHEN estado_id = 'WI' THEN indice_dia_semana END) AS indice_wi,
    ROUND(AVG(indice_dia_semana), 4) AS indice_medio
FROM workspace.m5_marts.mart_sazonalidade_dia_semana
GROUP BY categoria_id, dia_semana_nome, ordem_dia_semana
ORDER BY categoria_id, ordem_dia_semana

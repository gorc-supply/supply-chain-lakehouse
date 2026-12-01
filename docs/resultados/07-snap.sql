-- Efeito do SNAP por estado e categoria (média dos efeitos por dia da semana).
SELECT
    estado_id,
    categoria_id,
    dias_com_snap,
    dias_sem_snap,
    media_diaria_com_snap,
    media_diaria_sem_snap,
    efeito_snap_pct,
    efeito_snap_min_dia_semana,
    efeito_snap_max_dia_semana
FROM workspace.m5_marts.mart_efeito_snap
ORDER BY estado_id, categoria_id

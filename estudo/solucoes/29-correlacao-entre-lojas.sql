-- 29 · Lojas que se movem juntas (correlação) (desafio)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- Self-join com desigualdade para pegar cada par uma vez só; CORR é agregação.
WITH semanas AS (
    SELECT estado_id, categoria_id, loja_id, semana_walmart, unidades
    FROM workspace.m5_marts.mart_demanda_semanal_categoria
    WHERE semana_completa
)

SELECT
    loja_a.estado_id,
    loja_a.categoria_id,
    loja_a.loja_id AS loja_a,
    loja_b.loja_id AS loja_b,
    ROUND(CORR(loja_a.unidades, loja_b.unidades), 3) AS correlacao,
    COUNT(*) AS semanas
FROM semanas AS loja_a
INNER JOIN semanas AS loja_b
    ON loja_a.estado_id = loja_b.estado_id
    AND loja_a.categoria_id = loja_b.categoria_id
    AND loja_a.semana_walmart = loja_b.semana_walmart
    AND loja_a.loja_id < loja_b.loja_id
GROUP BY loja_a.estado_id, loja_a.categoria_id, loja_a.loja_id, loja_b.loja_id
ORDER BY loja_a.estado_id, loja_a.categoria_id, correlacao DESC

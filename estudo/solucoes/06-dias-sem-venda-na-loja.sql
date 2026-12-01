-- 06 · Dias em que a loja não vendeu nada (intermediário)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- Anti-join: todas as combinações loja × dia, menos as que têm alguma venda.
SELECT
    lojas.loja_id,
    calendario.data,
    calendario.evento_nome_1
FROM workspace.m5_marts.dim_loja AS lojas
CROSS JOIN workspace.m5_marts.dim_calendario AS calendario
WHERE
    calendario.data <= DATE'2016-05-22'
    AND NOT EXISTS (
        SELECT 1
        FROM workspace.m5_marts.fct_vendas_diarias AS fato
        WHERE
            fato.loja_id = lojas.loja_id
            AND fato.data = calendario.data
            AND fato.unidades > 0
    )
ORDER BY lojas.loja_id, calendario.data

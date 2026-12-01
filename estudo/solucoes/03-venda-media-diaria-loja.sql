-- 03 · Venda média diária por loja, sem o Natal (intermediário)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- Dois níveis de agregação: soma por loja e dia, depois média por loja.
WITH vendas_por_loja_dia AS (
    SELECT
        loja_id,
        data,
        SUM(unidades) AS unidades
    FROM workspace.m5_marts.fct_vendas_diarias
    WHERE NOT antes_lancamento
    GROUP BY loja_id, data
)

SELECT
    vendas_por_loja_dia.loja_id,
    lojas.estado_id,
    ROUND(AVG(vendas_por_loja_dia.unidades), 1) AS media_diaria,
    COUNT(*) AS dias
FROM vendas_por_loja_dia
INNER JOIN workspace.m5_marts.dim_loja AS lojas
    ON vendas_por_loja_dia.loja_id = lojas.loja_id
INNER JOIN workspace.m5_marts.dim_calendario AS calendario
    ON vendas_por_loja_dia.data = calendario.data
WHERE COALESCE(calendario.evento_nome_1, '') != 'Christmas'
GROUP BY vendas_por_loja_dia.loja_id, lojas.estado_id
ORDER BY media_diaria DESC

-- 09 · Último preço de cada item em cada loja (intermediário)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- Deduplicação: numera as semanas de cada loja×item da mais nova para a mais velha e fica com a primeira.
SELECT
    loja_id,
    item_id,
    semana_walmart,
    preco_venda
FROM workspace.m5_staging.stg_m5__precos
WHERE estado_id = 'CA'
QUALIFY ROW_NUMBER() OVER (PARTITION BY loja_id, item_id ORDER BY semana_walmart DESC) = 1
ORDER BY loja_id, item_id

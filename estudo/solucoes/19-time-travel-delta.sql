-- 19 · Time travel no Delta: o fato antes e depois do incremental (avançado)
-- Solução comentada. Rode no SQL Editor do Databricks (catálogo workspace) ou com tools/sql.py.

-- 1) Ache a versão do MERGE no histórico (colunas version, timestamp, operation).
DESCRIBE HISTORY workspace.m5_marts.fct_vendas_diarias
;
-- 2) Compare a versão anterior ao MERGE com a atual. No meu build o MERGE foi a versão 27, então a anterior é a 26;
--    no seu workspace o número pode ser outro.
SELECT 'antes do merge' AS momento, COUNT(*) AS linhas, MAX(data) AS ultimo_dia
FROM workspace.m5_marts.fct_vendas_diarias VERSION AS OF 26
UNION ALL
SELECT 'atual' AS momento, COUNT(*) AS linhas, MAX(data) AS ultimo_dia
FROM workspace.m5_marts.fct_vendas_diarias

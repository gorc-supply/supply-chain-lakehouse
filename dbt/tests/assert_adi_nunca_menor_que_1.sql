-- Regra: o ADI (intervalo médio entre vendas não nulas) nunca é menor que 1 período, em nenhum dos dois grãos.
-- ADI < 1 só aconteceria com duas vendas no mesmo período, o que indica chave duplicada.
SELECT
    serie_id,
    adi_diario,
    adi_semanal
FROM {{ ref('mart_intermitencia') }}
WHERE adi_diario < 1 OR adi_semanal < 1

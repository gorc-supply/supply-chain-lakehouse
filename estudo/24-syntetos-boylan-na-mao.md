# 24 · Syntetos-Boylan de três séries, na mão

**Nível:** desafio

## Contexto

Entender a classificação de intermitência passa por calculá-la uma vez sem macro.

## Pergunta

Para as séries `FOODS_3_090_CA_1`, `HOBBIES_1_001_CA_1` e `HOUSEHOLD_1_118_TX_2`, calcule no grão diário o ADI (média dos intervalos entre vendas, a partir da primeira venda), o CV² dos tamanhos não nulos e a classe, e compare com o mart.

## Tabelas

- `workspace.m5_marts.fct_vendas_diarias`
- `workspace.m5_marts.mart_intermitencia`

## Formato esperado do resultado

`serie_id`, `adi`, `cv2`, `classe`, `classe_no_mart`. Uma linha por série.

<details>
<summary>Dica (abra só se travar)</summary>

Intervalo: `DATEDIFF(data, LAG(data))` só nos dias com venda. CV² = `POWER(STDDEV_POP(unidades) / AVG(unidades), 2)` nos dias com venda. Cortes: 1,32 e 0,49.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/24-syntetos-boylan-na-mao.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

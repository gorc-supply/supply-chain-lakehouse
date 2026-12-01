# 15 · Maiores sequências de dias sem venda (gaps and islands)

**Nível:** avançado

## Contexto

Uma sequência longa de zeros num item que vende pode ser ruptura. O primeiro passo é achar as sequências.

## Pergunta

Na loja CA_1, depois do lançamento de cada item, quais são as 10 maiores sequências de dias consecutivos com zero unidades?

## Tabelas

- `workspace.m5_marts.fct_vendas_diarias`

## Formato esperado do resultado

`serie_id`, `inicio`, `fim`, `dias`. Uma linha por sequência, as 10 maiores.

<details>
<summary>Dica (abra só se travar)</summary>

Nos dias com zero, `data - ROW_NUMBER()` (em dias) é constante dentro de uma sequência contínua: isso vira a chave do grupo.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/15-gaps-and-islands-dias-sem-venda.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

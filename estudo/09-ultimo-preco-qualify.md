# 09 · Último preço de cada item em cada loja

**Nível:** intermediário

## Contexto

O cadastro de preço tem uma linha por semana; o sistema de reposição só quer o preço vigente (o mais recente).

## Pergunta

Qual o último preço registrado de cada item em cada loja da Califórnia, e em que semana?

## Tabelas

- `workspace.m5_staging.stg_m5__precos`

## Formato esperado do resultado

`loja_id`, `item_id`, `semana_walmart`, `preco_venda`. Uma linha por loja e item.

<details>
<summary>Dica (abra só se travar)</summary>

`ROW_NUMBER()` ordenando a semana de forma decrescente e `QUALIFY ... = 1`. Sem `QUALIFY`, precisaria de subconsulta.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/09-ultimo-preco-qualify.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

# 06 · Dias em que a loja não vendeu nada

**Nível:** intermediário

## Contexto

Um dia sem nenhuma venda na loja inteira é loja fechada, falha de sistema ou dado faltando. Vale saber quais são.

## Pergunta

Para cada loja, em quais dias (até 22/05/2016) não houve nenhuma unidade vendida?

## Tabelas

- `workspace.m5_marts.dim_calendario`
- `workspace.m5_marts.dim_loja`
- `workspace.m5_marts.fct_vendas_diarias`

## Formato esperado do resultado

`loja_id`, `data`, `evento_nome_1`. Uma linha por loja e dia sem venda.

<details>
<summary>Dica (abra só se travar)</summary>

Combine todas as lojas com todos os dias (`CROSS JOIN`) e mantenha só os pares para os quais `NOT EXISTS` uma venda positiva.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/06-dias-sem-venda-na-loja.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

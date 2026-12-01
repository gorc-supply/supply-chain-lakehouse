# 14 · Top 3 itens por departamento em cada loja

**Nível:** avançado

## Contexto

Para a revisão de gôndola, cada gerente de loja quer os 3 campeões de cada departamento.

## Pergunta

Em 2015, quais os 3 itens com mais unidades em cada departamento de cada loja?

## Tabelas

- `workspace.m5_marts.fct_vendas_diarias`

## Formato esperado do resultado

`loja_id`, `departamento_id`, `posicao`, `item_id`, `unidades`. Três linhas por loja e departamento.

<details>
<summary>Dica (abra só se travar)</summary>

Top-N por grupo: `ROW_NUMBER() OVER (PARTITION BY loja_id, departamento_id ORDER BY unidades DESC, item_id)` e `QUALIFY posicao <= 3`.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/14-top-3-por-departamento.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

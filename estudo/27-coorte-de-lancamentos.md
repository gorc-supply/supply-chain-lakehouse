# 27 · Coorte de lançamentos: como vendem as primeiras 8 semanas

**Nível:** desafio

## Contexto

Forecast de item novo usa análogos: como itens lançados antes se comportaram no começo.

## Pergunta

Para itens lançados (primeira venda) depois de 31/03/2011, agrupados por trimestre de lançamento, qual a média semanal de unidades nas 8 primeiras semanas e quantas séries há em cada coorte?

## Tabelas

- `workspace.m5_intermediate.int_m5__primeira_venda`
- `workspace.m5_intermediate.int_m5__vendas_semanais`

## Formato esperado do resultado

`trimestre_lancamento`, `series`, `media_semanal_8s`. Uma linha por trimestre.

<details>
<summary>Dica (abra só se travar)</summary>

Numere as semanas de cada série a partir da primeira (`ROW_NUMBER` em `int_m5__vendas_semanais`, que já começa na primeira venda) e fique com as 8 primeiras.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/27-coorte-de-lancamentos.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

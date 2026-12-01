# 01 · Os 10 itens que mais venderam em 2015

**Nível:** intermediário

## Contexto

O comercial quer saber quais itens puxaram o volume da rede em 2015, somando todas as lojas.

## Pergunta

Quais são os 10 itens com mais unidades vendidas em 2015, somando as 10 lojas?

## Tabelas

- `workspace.m5_marts.fct_vendas_diarias`

## Formato esperado do resultado

`item_id`, `unidades_2015`. Uma linha por item, 10 linhas, do maior para o menor.

<details>
<summary>Dica (abra só se travar)</summary>

Filtro por ano na data, agregação por item, ordenação e limite. Nada de window ainda.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/01-top-itens-2015.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

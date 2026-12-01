# 18 · Venda nos 3 dias antes e depois de cada evento

**Nível:** avançado

## Contexto

Alguns eventos antecipam compra (o consumidor abastece antes) e outros deixam ressaca depois.

## Pergunta

Para cada dia de evento de 2015, qual a média diária de unidades de FOODS na Califórnia nos 3 dias antes e nos 3 dias depois?

## Tabelas

- `workspace.m5_marts.dim_calendario`
- `workspace.m5_intermediate.int_m5__vendas_diarias_estado_categoria`

## Formato esperado do resultado

`data`, `evento_nome_1`, `media_3_dias_antes`, `media_3_dias_depois`. Uma linha por dia de evento.

<details>
<summary>Dica (abra só se travar)</summary>

Join por intervalo de datas: `ON vendas.data BETWEEN DATE_SUB(evento.data, 3) AND DATE_SUB(evento.data, 1)` e outro para depois. `AVG(CASE ...)` separa os dois lados num join só.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/18-antes-e-depois-do-evento.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

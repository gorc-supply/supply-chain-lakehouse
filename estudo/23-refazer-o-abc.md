# 23 · Refaça o ABC da CA_1 do zero e confira com o mart

**Nível:** desafio

## Contexto

Auditoria: a classificação ABC do `mart_abc_xyz` precisa ser reproduzível por alguém que só leu a definição em `docs/metricas.md`.

## Pergunta

Recalcule a classe ABC das séries da loja CA_1 (valor nas últimas 52 semanas completas, A < 80% e B < 95% da participação acumulada até a série anterior) e conte quantas séries batem e quantas divergem do mart.

## Tabelas

- `workspace.m5_intermediate.int_m5__vendas_semanais`
- `workspace.m5_marts.mart_abc_xyz`

## Formato esperado do resultado

`classe_mart`, `classe_recalculada`, `series`. Uma linha por combinação (o ideal é só a diagonal).

<details>
<summary>Dica (abra só se travar)</summary>

Quatro passos: (1) as 52 últimas semanas completas com `DENSE_RANK`; (2) valor por série; (3) participação acumulada com window e desempate por `serie_id`; (4) `CASE` com o acumulado anterior. Depois junte com o mart.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/23-refazer-o-abc.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

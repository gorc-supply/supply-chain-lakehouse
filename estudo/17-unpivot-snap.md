# 17 · UNPIVOT das flags de SNAP

**Nível:** avançado

## Contexto

No calendário cru, o SNAP vem em três colunas (`snap_CA`, `snap_TX`, `snap_WI`). Para comparar estados é melhor uma linha por estado.

## Pergunta

Em 2015, quantos dias de SNAP cada estado teve em cada mês?

## Tabelas

- `workspace.m5_raw.calendar`

## Formato esperado do resultado

`estado`, `mes`, `dias_snap`. Uma linha por estado e mês.

<details>
<summary>Dica (abra só se travar)</summary>

`UNPIVOT (snap FOR estado IN (snap_CA AS CA, snap_TX AS TX, snap_WI AS WI))` transforma as três colunas em pares estado/valor.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/17-unpivot-snap.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

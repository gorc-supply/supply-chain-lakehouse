# 19 · Time travel no Delta: o fato antes e depois do incremental

**Nível:** avançado

## Contexto

O `fct_vendas_diarias` recebeu um MERGE incremental com 28 dias novos. O Delta guarda as versões anteriores.

## Pergunta

Quantas linhas e qual o último dia o fato tinha na versão imediatamente anterior ao MERGE, e quantas tem hoje?

## Tabelas

- `workspace.m5_marts.fct_vendas_diarias`

## Formato esperado do resultado

`momento`, `linhas`, `ultimo_dia`. Duas linhas (antes do merge, atual).

<details>
<summary>Dica (abra só se travar)</summary>

`DESCRIBE HISTORY` mostra as versões e a operação de cada uma (olhe só `version`, `timestamp` e `operation`). Depois, `SELECT ... FROM tabela VERSION AS OF <n>`.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/19-time-travel-delta.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

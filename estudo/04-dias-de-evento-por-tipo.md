# 04 · Dias de evento por tipo e ano

**Nível:** intermediário

## Contexto

Antes de medir efeito de evento, é bom saber quantos dias de cada tipo existem por ano.

## Pergunta

Quantos dias de evento de cada tipo (Sporting, Cultural, National, Religious) houve em cada ano, considerando os dois campos de evento?

## Tabelas

- `workspace.m5_marts.dim_calendario`

## Formato esperado do resultado

`ano`, `sporting`, `cultural`, `national`, `religious`. Uma linha por ano.

<details>
<summary>Dica (abra só se travar)</summary>

`COUNT(*) FILTER (WHERE ...)` ou `COUNT_IF(...)` deixa cada tipo virar uma coluna sem PIVOT.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/04-dias-de-evento-por-tipo.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

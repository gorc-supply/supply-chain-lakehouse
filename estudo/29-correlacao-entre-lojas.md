# 29 · Lojas que se movem juntas (correlação)

**Nível:** desafio

## Contexto

Se duas lojas têm demanda muito correlacionada, um choque numa costuma aparecer na outra, o que interessa a quem planeja o CD.

## Pergunta

Para cada par de lojas do mesmo estado e cada categoria, qual a correlação das unidades semanais (semanas completas)?

## Tabelas

- `workspace.m5_marts.mart_demanda_semanal_categoria`

## Formato esperado do resultado

`estado_id`, `categoria_id`, `loja_a`, `loja_b`, `correlacao`, `semanas`. Uma linha por par e categoria.

<details>
<summary>Dica (abra só se travar)</summary>

Self-join da tabela com ela mesma por estado, categoria e semana, com `loja_a < loja_b` para não repetir pares; `CORR(a.unidades, b.unidades)`.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/29-correlacao-entre-lojas.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

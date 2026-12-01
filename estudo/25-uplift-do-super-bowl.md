# 25 · Uplift do Super Bowl, ano a ano

**Nível:** desafio

## Contexto

Eventos esportivos mexem em alimentos e bebidas. O mart calcula uplift contra o mesmo dia da semana nas 4 semanas anteriores sem evento.

## Pergunta

Reproduza, para FOODS na Califórnia, o uplift de cada Super Bowl (2011–2016) e compare com o valor do `mart_uplift_eventos`.

## Tabelas

- `workspace.m5_intermediate.int_m5__vendas_diarias_estado_categoria`
- `workspace.m5_marts.mart_uplift_eventos`

## Formato esperado do resultado

`data`, `unidades`, `base_recalculada`, `uplift_recalculado`, `uplift_no_mart`. Uma linha por Super Bowl.

<details>
<summary>Dica (abra só se travar)</summary>

Partição por dia da semana, `ROWS BETWEEN 4 PRECEDING AND 1 PRECEDING` e `AVG(CASE WHEN NOT tem_evento THEN unidades END)`. Calcule a window na série inteira e só depois filtre o Super Bowl.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/25-uplift-do-super-bowl.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

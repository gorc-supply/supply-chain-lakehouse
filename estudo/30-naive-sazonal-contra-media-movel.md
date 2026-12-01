# 30 · Forecast ingênuo: naive sazonal contra média móvel

**Nível:** desafio

## Contexto

Antes de qualquer modelo, o Forecast Lab precisa de uma linha de base. Duas clássicas: repetir o mesmo dia da semana passada (naive sazonal) e a média dos últimos 28 dias.

## Pergunta

Nos últimos 28 dias do M5 (25/04 a 22/05/2016), para cada estado e categoria (total diário), qual o MAE e o MAPE de cada método, e qual ganhou?

## Tabelas

- `workspace.m5_intermediate.int_m5__vendas_diarias_estado_categoria`

## Formato esperado do resultado

`estado_id`, `categoria_id`, `mae_naive_sazonal`, `mae_media_28d`, `mape_naive_sazonal`, `mape_media_28d`, `vencedor`. Uma linha por estado e categoria.

<details>
<summary>Dica (abra só se travar)</summary>

`LAG(unidades, 7)` dá o naive sazonal; `AVG(unidades) OVER (... ROWS BETWEEN 28 PRECEDING AND 1 PRECEDING)` dá a média móvel sem olhar o próprio dia (sem vazamento). Calcule as duas na série inteira e só depois filtre os 28 dias.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/30-naive-sazonal-contra-media-movel.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

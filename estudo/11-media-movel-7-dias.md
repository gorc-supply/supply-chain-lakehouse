# 11 · Média móvel de 7 dias de uma série

**Nível:** avançado

## Contexto

Para enxergar tendência num item de giro alto, o planejador suaviza a venda diária com 7 dias (uma semana inteira tira o efeito do dia da semana).

## Pergunta

Para a série `FOODS_3_090_CA_1`, em janeiro e fevereiro de 2016, qual a venda diária e a média móvel dos últimos 7 dias (incluindo o dia)?

## Tabelas

- `workspace.m5_marts.fct_vendas_diarias`

## Formato esperado do resultado

`data`, `unidades`, `media_movel_7d`, `dias_na_janela`. Uma linha por dia.

<details>
<summary>Dica (abra só se travar)</summary>

Frame `ROWS BETWEEN 6 PRECEDING AND CURRENT ROW`. Cuidado: se filtrar janeiro antes da window, os primeiros dias de janeiro perdem os dias de dezembro.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/11-media-movel-7-dias.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

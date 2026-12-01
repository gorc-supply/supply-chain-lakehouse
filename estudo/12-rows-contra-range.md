# 12 · ROWS contra RANGE quando falta dia

**Nível:** avançado

## Contexto

Se um dia some da série (aqui: tiramos o Natal), 'as últimas 28 linhas' e 'os últimos 28 dias' deixam de ser a mesma coisa.

## Pergunta

Para o total diário da loja CA_1 sem os dias de Natal, compare em dezembro de 2015 e janeiro de 2016 a média das últimas 28 linhas (ROWS) com a média dos últimos 28 dias de calendário (RANGE).

## Tabelas

- `workspace.m5_marts.fct_vendas_diarias`

## Formato esperado do resultado

`data`, `unidades`, `media_28_linhas`, `media_28_dias`, `linhas_na_janela_range`. Uma linha por dia.

<details>
<summary>Dica (abra só se travar)</summary>

Ordene por um número de dia (`DATEDIFF(data, DATE'2011-01-29')`) e use `RANGE BETWEEN 27 PRECEDING AND CURRENT ROW`. Depois do Natal, a janela RANGE tem 27 linhas e a ROWS anda um dia a mais para trás.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/12-rows-contra-range.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

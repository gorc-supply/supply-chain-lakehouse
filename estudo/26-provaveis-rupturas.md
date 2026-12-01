# 26 · Prováveis rupturas em itens de giro alto

**Nível:** desafio

## Contexto

O M5 não tem estoque, mas um item que vende 5+ unidades por dia e fica uma semana inteira zerado provavelmente faltou na gôndola. É um indício, não prova.

## Pergunta

Na loja CA_1, quantas sequências de 7 ou mais dias seguidos com zero existem em séries com média de 5 ou mais unidades por dia (depois do lançamento), por categoria, e quantas séries foram afetadas?

## Tabelas

- `workspace.m5_marts.fct_vendas_diarias`

## Formato esperado do resultado

`categoria_id`, `sequencias`, `series_afetadas`, `dias_zerados`. Uma linha por categoria.

<details>
<summary>Dica (abra só se travar)</summary>

Combine o exercício 15 (gaps and islands) com um filtro de giro calculado numa CTE à parte (média diária por série).

</details>

---

Tente primeiro. A solução comentada está em `solucoes/26-provaveis-rupturas.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

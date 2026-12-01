# 21 · Dias até a próxima venda com LEAD

**Nível:** avançado

## Contexto

O intervalo entre vendas é a base do ADI (Syntetos-Boylan). Aqui você calcula olhando para a frente.

## Pergunta

Na loja CA_1, para cada categoria, qual a média e o máximo de dias entre uma venda e a próxima venda do mesmo item?

## Tabelas

- `workspace.m5_marts.fct_vendas_diarias`

## Formato esperado do resultado

`categoria_id`, `intervalo_medio_dias`, `intervalo_maximo_dias`, `vendas`. Uma linha por categoria.

<details>
<summary>Dica (abra só se travar)</summary>

Filtre só os dias com venda e use `LEAD(data) OVER (PARTITION BY serie_id ORDER BY data)`. A última venda de cada série fica sem próxima (nulo) e não entra na média.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/21-dias-ate-a-proxima-venda.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

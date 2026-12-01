# 03 · Venda média diária por loja, sem o Natal

**Nível:** intermediário

## Contexto

Para dimensionar reposição, o planejador olha a venda média de um dia normal da loja. O Natal (loja fechada) distorce.

## Pergunta

Qual a venda média diária (unidades) de cada loja, contando só itens já lançados e excluindo os dias de Natal?

## Tabelas

- `workspace.m5_marts.fct_vendas_diarias`
- `workspace.m5_marts.dim_calendario`
- `workspace.m5_marts.dim_loja`

## Formato esperado do resultado

`loja_id`, `estado_id`, `media_diaria`, `dias`. Uma linha por loja.

<details>
<summary>Dica (abra só se travar)</summary>

Primeiro some por loja e dia (CTE), depois tire a média. Fazer a média direto no fato dá média por item, não por dia.

</details>

---

Tente primeiro. A solução comentada está em `solucoes/03-venda-media-diaria-loja.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

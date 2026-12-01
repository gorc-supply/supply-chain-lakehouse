# 20 · Corrija a consulta: a receita está inflada

**Nível:** avançado

## Contexto

Um colega escreveu a consulta abaixo para a receita de 2016 de cada item na loja CA_1, e os totais vieram centenas de vezes maiores do que a coluna `receita` do fato mostra.

```sql
SELECT
    vendas.item_id,
    SUM(vendas.unidades * precos.preco_venda) AS receita_2016
FROM workspace.m5_marts.fct_vendas_diarias AS vendas
INNER JOIN workspace.m5_staging.stg_m5__precos AS precos
    ON vendas.item_id = precos.item_id
    AND vendas.loja_id = precos.loja_id
WHERE vendas.loja_id = 'CA_1' AND YEAR(vendas.data) = 2016
GROUP BY vendas.item_id
```

## Pergunta

O que está errado e como fica a consulta correta? Prove contando as linhas do fato filtrado antes e depois do join.

## Tabelas

- `workspace.m5_marts.fct_vendas_diarias`
- `workspace.m5_staging.stg_m5__precos`

## Formato esperado do resultado

`item_id`, `receita_2016`, `receita_2016_pelo_fato`. Uma linha por item; as duas receitas devem bater.

<details>
<summary>Dica (abra só se travar)</summary>

Qual é o grão de cada tabela? O preço tem uma linha por semana. Quantas linhas de preço cada venda diária encontra nesse join?

</details>

---

Tente primeiro. A solução comentada está em `solucoes/20-corrigir-consulta-errada.sql`; abra só depois de ter uma consulta sua rodando.
Quando terminar, marque em [progresso.md](progresso.md).

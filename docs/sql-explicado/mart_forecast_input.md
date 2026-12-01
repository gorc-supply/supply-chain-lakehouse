# `mart_forecast_input` — a entrada do Forecast Lab

**Pergunta de negócio:** o que o modelo de forecast precisa receber, pronto, sem ele ter que repetir a limpeza? Uma
série longa por item, loja e dia com a variável-alvo (`unidades`), os regressores conhecidos (preço, eventos, SNAP,
calendário) e a marca de pré-lançamento.

**Grão:** série × dia. **Chave:** (`item_id`, `loja_id`, `data`). **Código:**
[`mart_forecast_input.sql`](../../dbt/models/marts/mart_forecast_input.sql). **Contrato:**
[contrato-forecast-lab.md](../contrato-forecast-lab.md).

## CTE por CTE

1. `fato` — import do `fct_vendas_diarias` (o fato incremental).
2. `calendario` — import do `dim_calendario`.
3. `SELECT` final — `INNER JOIN` por data, trazendo do calendário o que o fato não guarda (dia da semana do M5, nome
   do dia, mês, ano).

É o modelo mais simples do projeto, de propósito. A complexidade está a montante: o unpivot no staging, o preço
semanal e o SNAP do estado certo em `int_m5__vendas_diarias_enriquecidas`, a primeira venda em `int_m5__primeira_venda`.

## O que a consulta de conferência devolveu

| linhas | series | primeira data | última data | linhas pré-lançamento | linhas sem preço | sem preço depois do lançamento |
|---:|---:|---|---|---:|---:|---:|
| 59.181.090 | 30.490 | 2011-01-29 | 2016-05-22 | 12.384.870 | 12.299.413 | **0** |

Duas coisas que o contrato promete e que esse resultado confirma: (1) 21% das linhas são de antes do lançamento do
item na loja, e o Forecast Lab precisa descartá-las; (2) **preço nulo só acontece antes do lançamento**. Depois da
primeira venda toda linha tem preço, então o consumidor pode tratar preço nulo como "fora da loja" sem medo de estar
jogando fora venda real.

## Por que foi escrita assim

- **View, não tabela.** Materializar duplicaria 59 milhões de linhas que já estão no fato, e a view sempre reflete a
  última carga incremental. O custo de ser view é pago por quem lê, e quem lê é o export, que filtra por loja.
- **Os dias de pré-lançamento ficam, marcados.** Tirar no SQL seria decidir pelo consumidor; alguns métodos (ex.:
  modelos globais com variável de "idade do item") usam essa informação.
- **Sem colunas derivadas de forecast** (lags, médias móveis da série). Isso é engenharia de atributos do modelo e
  muda com o método; fica no Forecast Lab.

## Cuidado de performance

O export ([`tools/exportar_forecast_input.py`](../../tools/exportar_forecast_input.py)) baixa por loja, com filtros
opcionais de categoria e data, em Arrow (`fetchall_arrow`), direto para Parquet com zstd. O fato tem *liquid
clustering* por `loja_id` e `data` (conferido com `DESCRIBE DETAIL`: `clusteringColumns = ["loja_id","data"]`), mas hoje
são só 5 arquivos (299 MB), então o filtro por loja pula pouca coisa. O clustering passa a pagar quando o fato crescer
ou receber mais cargas incrementais; a leitura por loja já está no formato certo para isso.

No meu PC o Smart App Control do Windows bloqueia a DLL de Parquet do `pyarrow` 26 (`_parquet`). O script detecta e
grava Arrow IPC (`.arrow`, que o pandas e o polars leem igual) com um aviso; em outro computador, ou no CI, sai Parquet.

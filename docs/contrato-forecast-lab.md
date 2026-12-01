# Contrato de dados: `mart_forecast_input` → Forecast Lab

O Forecast Lab (Python + Streamlit, mesmo M5) lê este mart. O contrato diz o que ele pode assumir; se algo aqui
mudar, muda a versão.

- **Versão:** 1.0 (01/12/2026)
- **Objeto:** `workspace.m5_marts.mart_forecast_input` (view sobre `fct_vendas_diarias`)
- **Grão:** uma linha por série (item × loja) e dia.
- **Chave:** (`item_id`, `loja_id`, `data`), única (testada no fato pelo dbt).
- **Cobertura:** do primeiro dia do M5 (29/01/2011) ao último dia carregado (22/05/2016 com a fonte `evaluation`),
  **sem buracos** por série (teste `assert_fato_sem_lacunas_de_dias`). Recorte de estados/lojas conforme o
  [ADR-001](decisions/ADR-001-recorte-de-dados.md).
- **Exportação:** [`tools/exportar_forecast_input.py`](../tools/exportar_forecast_input.py) grava Parquet
  particionado por loja fora do repositório.

## Colunas

| Coluna | Tipo | Nulo? | Regra |
|---|---|---|---|
| `serie_id` | string | não | `item_id + '_' + loja_id` |
| `item_id` | string | não | |
| `departamento_id` | string | não | ex. `FOODS_3` |
| `categoria_id` | string | não | `FOODS`, `HOBBIES`, `HOUSEHOLD` |
| `loja_id` | string | não | ex. `CA_1` |
| `estado_id` | string | não | `CA`, `TX`, `WI` |
| `data` | date | não | |
| `unidades` | int | não | ≥ 0. **Alvo do forecast.** Zero pode ser falta de demanda ou ruptura (o M5 não tem estoque) |
| `preco_venda` | decimal(10,2) | sim | preço da semana Walmart; nulo quando o item não tinha preço na loja (em geral antes do lançamento) |
| `tem_evento` | boolean | não | |
| `evento_nome_1`, `evento_tipo_1` | string | sim | nulos sem evento |
| `evento_nome_2`, `evento_tipo_2` | string | sim | raros |
| `snap_ativo` | boolean | não | SNAP no estado da loja |
| `dia_semana_m5` | int | não | 1 = sábado ... 7 = sexta (convenção do M5) |
| `dia_semana_nome` | string | não | em inglês |
| `mes` | int | não | 1–12 |
| `ano` | int | não | |
| `semana_walmart` | int | não | `wm_yr_wk` (sábado a sexta); **não é contínua** (11152 → 11201) |
| `antes_lancamento` | boolean | não | verdadeiro antes da primeira venda da série, ou em toda a série se ela nunca vendeu |

## O que o consumidor deve fazer

- Descartar (ou tratar à parte) as linhas com `antes_lancamento = true` antes de treinar.
- Não preencher preço nulo com zero: preço nulo significa "sem preço", não "grátis".
- Usar `mart_intermitencia.classe_sb` para escolher o método por série (smooth/erratic → métodos clássicos;
  intermittent/lumpy → Croston/SBA/TSB ou agregação temporal).

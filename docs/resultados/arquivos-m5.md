# Arquivos do M5 (download de 01/12/2026)

Fonte: competição **M5 Forecasting – Accuracy** no Kaggle (`kaggle competitions download -c m5-forecasting-accuracy`,
CLI `kaggle` 2.2.5), baixada por [ingestion/baixar_m5.ps1](../../ingestion/baixar_m5.ps1) para `%USERPROFILE%\dados\m5\`
(fora do repositório). Os dados brutos **não** são versionados.

Contagens feitas com `wc -l`, `head -1` e `awk` sobre os CSVs descompactados; hashes com `sha256sum`.

## Arquivos originais

| Arquivo | Bytes | Linhas (sem cabeçalho) | Colunas | SHA-256 |
|---|---:|---:|---:|---|
| `m5-forecasting-accuracy.zip` | 48.009.163 | — | — | `0349ba38a2efd30d0f5acc6394c1110e140e1a990c650d7b5ca44c5b25dd12f5` |
| `calendar.csv` | 103.469 | 1.969 | 14 | `d12b5914ef03e66649adf5dd9e996e6602251c22b7a6af8f1f7e3aa12f8860f5` |
| `sales_train_validation.csv` | 120.007.726 | 30.490 | 1.919 (6 + d_1…d_1913) | `f368e66ed1dbecb48b2cc8fc589bf68b3deddbbb36bf5c88b4d6d0a09b9b6724` |
| `sales_train_evaluation.csv` | 121.736.518 | 30.490 | 1.947 (6 + d_1…d_1941) | `4b4a47c44c38380d2a9168216fea8c9ff2f31b1ddb772f8a0995952a038b8aa0` |
| `sell_prices.csv` | 203.395.785 | 6.841.121 | 4 | `9da3ad1f8b8ccacdbdc70612191dd375ec24a4ac6625c24b75b3bc60b0bed2ef` |
| `sample_submission.csv` | 5.228.786 | 60.980 | 29 | `eb7597afbec367475ef25dc6dbbc009b8faa47fa2107252c72a029e3cdf72343` (não usado) |

Os CSVs somam **445 MB** descompactados.

## O que conferi contra a descrição do PROMPT

| Item | Esperado | Encontrado |
|---|---|---|
| Itens | 3.049 | 3.049 |
| Lojas | 10 (CA 4, TX 3, WI 3) | 10: CA_1–CA_4, TX_1–TX_3, WI_1–WI_3, cada uma com 3.049 séries |
| Estados / categorias / departamentos | 3 / 3 / 7 | 3 / 3 / 7 |
| Séries | 30.490 | 30.490 (12.196 na Califórnia) |
| Período do calendário | 2011–2016 | `d_1` = 29/01/2011 (sábado) a `d_1969` = 19/06/2016 |
| Fim do validation | `d_1913` | `d_1913` = 24/04/2016 |
| Fim do evaluation | `d_1941` | `d_1941` = 22/05/2016 (28 dias a mais) |

O calendário vai até `d_1969` porque cobre também os 28 dias de previsão da competição, que não têm vendas.

## Como subiram para o volume `workspace.m5_raw.arquivos`

A rede do meu PC baixa a ~45 KB/s, mas sobe rápido. Mesmo assim compactei os três arquivos grandes com
`gzip -9` (445 MB → 46 MB); o `read_files()` lê `.csv.gz` direto e o conteúdo é idêntico ao original.

| Arquivo no volume | Bytes | Como | SHA-256 do `.gz` |
|---|---:|---|---|
| `sales_train_validation.csv.gz` | 15.049.289 | CLI, 5 s | `64f439e65f194acd754e634445fc248f6d2e73619874702177aae18bd5449d83` |
| `sales_train_evaluation.csv.gz` | 15.336.690 | CLI, 5 s | `5bbcacf0d7de5f085e61b3b27654ca4cbb4baa2b34c2914a7eff40a466e0476a` |
| `sell_prices.csv.gz` | 15.258.261 | CLI, 4 s | `1270dfeb2a0a78df442e3d93aa73bb683208adf3d4a9b91c1a39446668fd3566` |
| `calendar.csv` | 103.469 | interface (Catalog Explorer → Upload to this volume) | o mesmo do original |

Comando da CLI (Databricks CLI 1.28):

```bash
databricks fs cp sell_prices.csv.gz dbfs:/Volumes/workspace/m5_raw/arquivos/sell_prices.csv.gz --overwrite -p supply-chain-lakehouse
```

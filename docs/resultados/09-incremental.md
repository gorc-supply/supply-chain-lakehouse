# Demonstração do incremental (`fct_vendas_diarias`)

Consulta: [09-incremental.sql](09-incremental.sql). O fato é `incremental` com estratégia `merge` e chave
(`item_id`, `loja_id`, `data`); numa execução incremental só entram os dias depois do último já carregado.

1. `dbt build --full-refresh --vars '{m5_fonte_vendas: validation}'` (arquivo até `d_1913`), recorte dos 3 estados.
2. Troca da fonte para `evaluation` (o padrão do `dbt_project.yml`) e `dbt build` **sem** `--full-refresh`.

| Momento | Lote de carga (`_carregado_em`) | Linhas | Séries | Dias | Primeiro dia | Último dia |
|---|---|---:|---:|---:|---|---|
| Depois do passo 1 | 2026-12-01 14:16 | 58.327.370 | 30.490 | 1.913 | 2011-01-29 | 2016-04-24 |
| Depois do passo 2 | 2026-12-01 14:16 | 58.327.370 | 30.490 | 1.913 | 2011-01-29 | 2016-04-24 |
|  | 2026-12-01 14:20 | **853.720** | 30.490 | **28** | 2016-04-25 | 2016-05-22 |

853.720 = 30.490 séries × 28 dias: o incremental inseriu exatamente os dias novos do arquivo `evaluation` e não
tocou nas 58,3 milhões de linhas anteriores. O modelo levou 17,7 s no incremental contra 51,2 s no build completo
([log do build completo](dbt-build-3estados-validation.txt), [log do incremental](dbt-build-final.txt)). O teste
singular `assert_fato_sem_lacunas_de_dias` confirma que nenhuma série ficou com buraco entre os dois lotes.

Detalhe que aprendi aqui: na primeira tentativa rodei só o fato (`dbt run --select fct_vendas_diarias`) com a var
trocada e ele não trouxe nada, porque as views de staging continuavam compiladas com a fonte antiga. Trocar a fonte é
trocar a var e rodar o pipeline a partir do staging.

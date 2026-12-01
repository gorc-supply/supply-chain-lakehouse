# Supply Chain Lakehouse

[![CI](https://github.com/gorc-supply/supply-chain-lakehouse/actions/workflows/ci.yml/badge.svg)](https://github.com/gorc-supply/supply-chain-lakehouse/actions/workflows/ci.yml)
[![dbt docs](https://img.shields.io/badge/dbt%20docs-GitHub%20Pages-FF694B)](https://gorc-supply.github.io/supply-chain-lakehouse/)
[![Portfólio](https://img.shields.io/badge/portf%C3%B3lio-gorc--supply.github.io-C9A96E)](https://gorc-supply.github.io/dados.html)

> **In English.** Demand-planning analytics on the M5 dataset (Walmart daily unit sales: 30,490 item-store series,
> 3 states, 2011–2016), built end to end at zero cost on Databricks Free Edition. Raw CSVs land in a Unity Catalog
> volume, become Delta tables through a dbt macro, and are modeled with dbt Core 1.12 (dbt-databricks 1.13): a
> macro-driven UNPIVOT in staging, an incremental merge fact table (59 million rows), and marts that answer planning
> questions with window functions, QUALIFY and PIVOT: ABC-XYZ, Syntetos-Boylan intermittency, event uplift, SNAP
> effect and price-volume elasticity. 93 generic data tests, 5 singular business-rule tests and a unit test pass on every
> build. The Power BI report is a PBIP generated as code (TMDL + PBIR), imported through the Databricks connector with
> OAuth. CI lints the SQL, parses the project and scans for secrets; the dbt docs site is on GitHub Pages. The headline
> finding: 73% of the series are intermittent at daily grain, and they carry 49% of the value of the A items, which is
> why method choice matters more than model tuning here.

Eu trabalho com planejamento de demanda e supply (SAP IBP) e vim do almoxarifado e do MRP na indústria automotiva.
A primeira coisa que aprendi lá foi que não existe "um" método de previsão para o portfólio inteiro. O item que vende
todo dia, sempre parecido, aceita uma média móvel. O item que vende uma vez a cada duas semanas, às vezes 1 e às vezes
20, quebra qualquer média, e é nele que o estoque de segurança fica errado. Classificar os itens por valor (ABC), por
previsibilidade (XYZ) e por padrão de demanda (Syntetos-Boylan) é o passo que decide que método usar e quanto esforço
cada item merece.

Este projeto faz isso em cima do M5, as vendas diárias de 3.049 itens em 10 lojas do Walmart que a competição M5 do
Kaggle tornou públicas. Ele também é a prova de quatro coisas que as vagas que eu procuro pedem juntas: **SQL
avançado, dbt, Databricks e Power BI**. E é a entrada do meu próximo projeto, o Forecast Lab.

## Arquitetura

```mermaid
flowchart LR
    K["Kaggle<br/>m5-forecasting-accuracy<br/>(baixado no PC)"] -->|"gzip + databricks fs cp<br/>+ upload pela interface"| V
    subgraph DBX["Databricks Free Edition · Unity Catalog (catálogo workspace)"]
        V["volume<br/>m5_raw.arquivos"] -->|"macro criar_tabelas_raw<br/>(read_files)"| R["m5_raw<br/>4 tabelas Delta"]
        R --> S["m5_staging<br/>UNPIVOT por macro,<br/>recorte por var"]
        S --> I["m5_intermediate<br/>primeira venda, semanais,<br/>estado × categoria"]
        I --> M["m5_marts<br/>estrela + fato incremental<br/>+ 10 marts"]
        WH["SQL warehouse<br/>2X-Small serverless"]
    end
    M -->|"Import, conector Databricks<br/>OAuth, ADBC"| PBI["Power BI<br/>PBIP (TMDL + PBIR)"]
    M -->|"mart_forecast_input<br/>(Parquet por loja)"| FL["Forecast Lab<br/>(próximo projeto)"]
    GH["GitHub Actions<br/>sqlfluff · dbt parse · check-secrets"] -.-> S
    M -.->|"dbt docs"| GP["GitHub Pages"]
```

Tudo roda no warehouse serverless da Free Edition, a partir do dbt no meu PC, com login OAuth (nenhum token gravado
em disco). O build completo, do staging aos marts, com os 99 testes (93 genéricos, 5 singulares de regra de negócio e 1 unit test), leva cerca de 3 minutos.

## O lineage

![Lineage no dbt docs](images/05-dbt-lineage.png)

O site completo, com a descrição de cada modelo e de cada coluna, está publicado em
**[gorc-supply.github.io/supply-chain-lakehouse](https://gorc-supply.github.io/supply-chain-lakehouse/)**.

![Página de um mart no dbt docs](images/06-dbt-docs-modelo.png)

## Os marts e a pergunta que cada um responde

O SQL de cada mart está explicado CTE por CTE, com amostras reais do resultado intermediário, o porquê de cada escolha
e um cuidado de performance, em [`docs/sql-explicado/`](docs/sql-explicado/).

| Mart | Pergunta | Técnicas | Explicação |
|---|---|---|---|
| `mart_demanda_semanal` | Como a demanda de cada item e loja evolui semana a semana? | médias móveis com `ROWS`, `LAG`, acumulado no ano, `DENSE_RANK` | [demanda semanal](docs/sql-explicado/mart_demanda_semanal.md) |
| `mart_abc_xyz` e `mart_abc_xyz_matriz` | Quais séries concentram valor e quais são previsíveis? | Pareto com window, `ROW_NUMBER`, `NTILE`, `PIVOT` | [ABC-XYZ](docs/sql-explicado/mart_abc_xyz.md) |
| `mart_intermitencia` | Que padrão de demanda cada série tem (Syntetos-Boylan)? | `LAG` sobre os dias com venda, `DENSE_RANK` como índice de semana, dois grãos | [intermitência](docs/sql-explicado/mart_intermitencia.md) |
| `mart_sazonalidade_dia_semana`, `mart_uplift_eventos`, `mart_efeito_snap` | Quanto o dia da semana, os eventos e o SNAP mexem na demanda? | linha de base com window particionada por dia da semana, agregação condicional | [sazonalidade e eventos](docs/sql-explicado/mart_sazonalidade_eventos.md) |
| `mart_preco_volume` | Quando o preço muda, o volume muda junto? | `LAG`, frames assimétricos (`CURRENT ROW AND 3 FOLLOWING`), elasticidade de arco | [preço e volume](docs/sql-explicado/mart_preco_volume.md) |
| `mart_forecast_input` | O que o Forecast Lab recebe? | view sobre o fato, contrato de dados | [forecast input](docs/sql-explicado/mart_forecast_input.md) |

Por baixo deles: o `stg_m5__vendas` desfaz o formato largo do M5 (uma coluna por dia) com `UNPIVOT`, e a lista das
1.941 colunas sai de uma macro que lê a própria tabela. O `fct_vendas_diarias` é incremental (`merge`). Quando troquei a
fonte do arquivo `validation` (até 24/04/2016) para o `evaluation`, ele inseriu exatamente as **853.720 linhas novas
(30.490 séries × 28 dias)** e não tocou nas 58,3 milhões que já estavam lá
([09-incremental.md](docs/resultados/09-incremental.md)).

![Contagem antes e depois do incremental](images/09-incremental.png)

As métricas (ADI, CV², ABC, XYZ, uplift, efeito SNAP, elasticidade) têm definição, fórmula, grão, filtros e endereço
no código em [`docs/metricas.md`](docs/metricas.md). Os limiares são `vars` do dbt, não números escondidos no SQL.

## O painel

Três páginas, cada uma com um título que afirma algo. O `Publicar na Web` é bloqueado no tenant que eu uso, então o
painel vem em [PDF](powerbi/export/supply-chain-lakehouse.pdf), prints e um
[vídeo de 1min20](powerbi/export/supply-chain-lakehouse.webm) navegando pelas páginas.

![Visão executiva](images/11-pbi-visao-executiva.png)
![ABC-XYZ e intermitência](images/12-pbi-abc-xyz-intermitencia.png)
![Eventos, SNAP e preço](images/13-pbi-eventos-preco.png)

O projeto do Power BI ([`powerbi/`](powerbi/)) é um PBIP gerado por código: o modelo em TMDL e as páginas em PBIR,
escritos por [`tools/pbip/gerar_pbip.py`](tools/pbip/gerar_pbip.py) a partir dos tipos reais das colunas. As 23
medidas DAX estão documentadas, com o porquê de cada padrão, em [`powerbi/MEDIDAS.md`](powerbi/MEDIDAS.md). Host e
HTTP path do workspace nunca entram no repositório: são parâmetros do Power Query que o
[`tools/pbip-sanitize.ps1`](tools/pbip-sanitize.ps1) troca por placeholders antes de cada commit.

## O que os dados mostram

Cada número abaixo sai de uma consulta salva em [`docs/resultados/`](docs/resultados/) (o `.sql` e o `.csv` com o
resultado, lado a lado).

**A maior parte das séries é intermitente no dia, e isso inclui as que mais valem.** No grão diário, 72,7% das 30.490
séries são *intermittent* e 18,2% *lumpy*; só 6,3% são *smooth*
([05-intermitencia](docs/resultados/05-intermitencia.csv)). Entre as séries classe A, as *intermittent* carregam 49,5%
do valor e as *lumpy* outros 14,0% ([10-abc-por-intermitencia](docs/resultados/10-abc-por-intermitencia.csv)). Ou seja:
o método clássico que funciona em série regular erraria justamente na metade do valor que mais importa.

**Agregar no tempo muda o problema.** As mesmas séries, olhadas por semana, são 52,4% *smooth*
([05-intermitencia](docs/resultados/05-intermitencia.csv)). Planejar reposição semanal não é só conveniência: é o que
torna boa parte da demanda previsível.

**O valor é concentrado como manda o Pareto.** As séries AX são 18,9% das séries e 48,6% do valor das últimas 52
semanas; as CZ são outros 18,9% das séries e só 2,5% do valor ([04-abc-xyz](docs/resultados/04-abc-xyz.csv)).

**Alimentos dominam o volume, e o fim de semana manda.** FOODS é 68,6% das unidades e 58,0% da receita
([01-recorte-e-volume](docs/resultados/01-recorte-e-volume.csv)). Sábado e domingo vendem de 11% a 26% acima de um dia
médio, conforme a categoria ([03-dia-da-semana](docs/resultados/03-dia-da-semana.csv)).

**O SNAP mexe em comida, e o tamanho do efeito depende do estado.** Nos dias de SNAP, FOODS vende 30,4% a mais em
Wisconsin, 15,9% no Texas e 10,3% na Califórnia; HOBBIES e HOUSEHOLD ficam entre +1% e +4%
([07-snap](docs/resultados/07-snap.csv)). Comparei dentro do mesmo dia da semana para o efeito não se misturar com o
fim de semana, mas ele ainda carrega o "começo do mês", porque os dias de SNAP são sempre na primeira quinzena.

**Feriados derrubam mais do que levantam.** O Natal zera as vendas (as lojas fecham), o Thanksgiving tira 37,2% e o Ano
Novo 21,1%; o maior ganho é o Labor Day, com +19,3%, contra o mesmo dia da semana nas quatro semanas anteriores sem
evento ([06-eventos](docs/resultados/06-eventos.csv)).

**Redução de preço vende mais; aumento nem sempre vende menos.** Nas reduções de 5% ou mais em FOODS, a elasticidade
mediana é -1,25; nos aumentos, +0,24 ([08-preco-volume](docs/resultados/08-preco-volume.csv)). Elasticidade positiva
em aumento de preço não é lei econômica quebrada: é o sinal de que promoção, sazonalidade e volta de preço acontecem
juntas, e o M5 não permite separar. Por isso o mart chama isso de elasticidade *aproximada*.

## Limitações

- **O M5 não tem estoque.** Venda zero pode ser falta de demanda ou falta de produto na gôndola (demanda censurada), e o
  dataset não diz qual. Contando no fato: das 1.438 séries de giro alto (5 unidades ou mais por dia), 1.254 tiveram
  ao menos uma semana inteira seguida sem venda ([11-sequencias-sem-venda](docs/resultados/11-sequencias-sem-venda.csv)),
  o que tem cara de ruptura, mas não dá para provar. Nada aqui fala em ruptura, cobertura ou giro como fato.
  O único indicador de estoque, `sim_estoque_seguranca`, é **simulado**, com premissas explícitas (lead time de 7 dias,
  z = 1,65) e marcado como inadequado para séries intermitentes.
- **Recorte:** usei os 3 estados (10 lojas, 30.490 séries). O piloto com uma loja e o build só da Califórnia estão
  medidos no [ADR-001](docs/decisions/ADR-001-recorte-de-dados.md); a diferença de tempo para o M5 inteiro foi pequena.
- **Uso dos dados:** as regras da competição permitem usar o M5 só para fins não comerciais, incluindo pesquisa
  acadêmica e educação, e proíbem redistribuir os dados ([ADR-007](docs/decisions/ADR-007-uso-dos-dados-m5.md)). Por
  isso não há nenhum arquivo do M5 aqui: [`ingestion/baixar_m5.ps1`](ingestion/baixar_m5.ps1) baixa com a sua conta,
  depois de você aceitar as regras. O que está publicado são só resultados agregados (por loja, categoria, classe ou faixa).
- **Free Edition:** é gratuita para uso não comercial, só tem compute serverless e um SQL warehouse 2X-Small, e tem cota
  diária de uso justo: se passar, o compute para até o dia seguinte (dados ficam). Contas inativas por muito tempo podem
  ser apagadas; aí é recarregar o volume e rodar o build de novo.
- **Correlação, não causa:** uplift de evento, efeito SNAP e elasticidade são comparações observacionais.

## Como reproduzir

Tempos medidos no meu PC (internet de ~45 KB/s para baixar; o upload é rápido) e na Free Edition.

| Etapa | Comando | Tempo |
|---|---|---|
| Ambiente | `uv venv` fora do OneDrive e `uv pip install -r requirements.txt` | ~35 min nesta rede (o `dbt-core` baixa um binário de 63 MB) |
| Login no Databricks | `powershell -File tools/login-databricks.ps1` (OAuth no navegador) | 1 min |
| Download do M5 | aceitar as regras no Kaggle, gerar o token e `powershell -File ingestion/baixar_m5.ps1` | ~20 min |
| Volume | `gzip -9` dos 3 CSVs grandes e `databricks fs cp ... dbfs:/Volumes/workspace/m5_raw/arquivos/` | 2 min + 15 s |
| Tabelas raw | `bash tools/dbt.sh run-operation criar_tabelas_raw` | 5 min 50 s |
| dbt | `bash tools/dbt.sh deps` e `bash tools/dbt.sh build` | ~3 min |
| Docs | `bash tools/dbt.sh docs generate` e `python tools/sanitizar_dbt_docs.py` | 1 min |
| Power BI | `powershell -File tools/pbip-sanitize.ps1 -Modo restaurar`, abrir `powerbi/SupplyChainLakehouse.pbip`, Atualizar e entrar com a conta do Databricks | 2 min |
| Antes de commitar | `powershell -File tools/pbip-sanitize.ps1 -Modo sanitizar` e `bash tools/check-secrets.sh` | segundos |

O `tools/dbt.sh` chama o dbt pelo `python.exe` do venv porque o Smart App Control do meu Windows bloqueia o `dbt.exe`
([ADR-002](docs/decisions/ADR-002-versao-dbt.md)); em outro PC, o `dbt` normal serve. O CI está em
[`.github/workflows/`](.github/workflows/): lint e parse em todo push, e um `dbt build` manual num schema separado
([ADR-006](docs/decisions/ADR-006-ci-sem-credencial.md)).

![CI verde](images/10-ci-verde.png)

## Como foi construído e o que eu aprendi

O projeto foi feito com o Claude Code como par, a partir de um roteiro que eu escrevi com as regras (custo zero, nenhum
número inventado, nenhum segredo no repositório). As decisões ficaram registradas em [`docs/decisions/`](docs/decisions/):
do recorte dos dados ao conector do Power BI.

Algumas coisas que só aprendi fazendo. O frame padrão de uma window com `ORDER BY` é `RANGE`, não `ROWS`, e a diferença
aparece no dia em que falta uma data. `semana_walmart` não é um número contínuo, então "as últimas 52 semanas" sai de
um ranking, não de uma subtração. O `dbt-databricks` coloca as propriedades da tabela Delta no comentário que vai para o
catálogo do dbt docs, e uma delas tinha o ID da conta: o site só é publicado depois de um sanitizador
([`tools/sanitizar_dbt_docs.py`](tools/sanitizar_dbt_docs.py)). E o Query Profile mostrou que juntar as windows de mesma
partição numa CTE economiza um shuffle inteiro ([Query Profile](docs/sql-explicado/mart_demanda_semanal.md#cuidado-de-performance-o-que-o-query-profile-mostrou)).

![Query Profile do mart mais pesado](images/08-query-profile.png)

O mais importante para mim é a pasta [`estudo/`](estudo/): 30 exercícios de SQL sobre estas mesmas tabelas, do
intermediário ao desafio (window frames, gaps and islands, top-N por grupo, `QUALIFY`, `PIVOT`/`UNPIVOT`, time travel do
Delta, uma consulta errada para corrigir e uma linha de base de forecast). As soluções comentadas estão separadas e foram
todas executadas no warehouse. O repositório pronto é a vitrine; ficar bom em SQL é o objetivo.

Outros prints: [volume com os arquivos](images/01-volume-m5.png) · [tabelas raw: schema](images/02-tabelas-raw.png) ·
[warehouse 2X-Small](images/03-sql-warehouse.png) · [saída do dbt build](images/04-dbt-build.png) ·
[lineage no Unity Catalog](images/07-uc-lineage.png). Todos passaram por máscara e OCR ([VERIFICACAO.md](images/VERIFICACAO.md)).

## Próximos passos

- **Forecast Lab:** ler o `mart_forecast_input` ([contrato](docs/contrato-forecast-lab.md)), escolher o método por classe de
  Syntetos-Boylan e comparar com as linhas de base ingênuas do exercício 30.
- Publicar os posts de [`docs/portfolio/`](docs/portfolio/). O projeto já está no meu portfólio, em
  [gorc-supply.github.io](https://gorc-supply.github.io/dados.html) (português, inglês e espanhol).
- Se a cota permitir, um job agendado na Free Edition para o build, no lugar do dbt local.

---

Gabriel Cunha · [portfólio](https://gorc-supply.github.io/) · [github.com/gorc-supply](https://github.com/gorc-supply) · Dados: M5 Forecasting – Accuracy (Kaggle, Walmart).

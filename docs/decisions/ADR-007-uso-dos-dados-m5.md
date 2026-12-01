# ADR-007 — Uso dos dados do M5 conforme as regras da competição

- **Data:** 01/12/2026
- **Status:** aceito

## O que as regras dizem

Lido em 01/12/2026 em [kaggle.com/competitions/m5-forecasting-accuracy/rules](https://www.kaggle.com/competitions/m5-forecasting-accuracy/rules)
(o cabeçalho da seção é "DATA ACCESS AND USE: Competition Use, Academic, Non-Commercial Use"):

> **A. Data Access and Use.** You may access and use the Competition Data for non-commercial purposes only, including
> for participating in the Competition and on Kaggle.com forums, and for academic research and education. (...)
>
> **B. Data Security.** (...) You agree not to transmit, duplicate, publish, redistribute or otherwise provide or make
> available the Competition Data to any party not participating in the Competition. (...)

## Decisão

- Uso **pessoal, educacional e não comercial** (portfólio e estudo de SQL), que é o que a regra A permite.
- **Nenhum arquivo do M5 no repositório**, nem no GitHub Pages, nem no PDF do Power BI: só o script que baixa
  ([`ingestion/baixar_m5.ps1`](../../ingestion/baixar_m5.ps1)), que exige que cada pessoa aceite as regras e use a
  própria conta do Kaggle. Os dados ficam em `%USERPROFILE%\dados\m5\` e no volume do meu workspace.
- O que é publicado são só **resultados agregados** (contagens, médias, classificações, índices por loja, categoria,
  classe ou faixa). Na primeira versão havia um print com 14 linhas da tabela raw e amostras de séries individuais em
  `docs/sql-explicado/`; a pedido do Gabriel (01/12/2026), o print 02 passou a mostrar só o schema da tabela e as
  amostras foram trocadas por agregados ([12-agregados-sql-explicado.md](../resultados/12-agregados-sql-explicado.md)).
  As versões antigas continuam no histórico do Git; ver o PENDENCIAS.md.
- O `mart_forecast_input` exportado pelo `tools/exportar_forecast_input.py` vai para uma pasta local fora do repositório,
  pelo mesmo motivo.

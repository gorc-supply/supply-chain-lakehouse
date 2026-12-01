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
- O que é publicado são **resultados agregados** (contagens, médias, classificações, índices) e **amostras pequenas** de
  poucas linhas usadas para explicar o SQL (`docs/sql-explicado/`) e um print da tabela raw (`images/02-tabelas-raw.png`,
  14 linhas). Considero isso ilustração de análise, não redistribuição do dataset; mas é uma leitura minha da regra B,
  e fica registrada como ponto de atenção no [PENDENCIAS.md](../../PENDENCIAS.md) para o Gabriel decidir se prefere
  tirar o print 02 e as amostras de linha.
- O `mart_forecast_input` exportado pelo `tools/exportar_forecast_input.py` vai para uma pasta local fora do repositório,
  pelo mesmo motivo.

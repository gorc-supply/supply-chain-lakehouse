# ADR-005 — Power BI: PBIP gerado por código, conector Databricks com OAuth, Import

- **Data:** 01/12/2026
- **Status:** aceito

## Contexto

O PROMPT pedia PBIP (TMDL + PBIR) montado por código, modo Import, host e HTTP path fora do repositório, e testar os
dois conectores, porque a Free Edition não aparece na documentação do conector (a Community Edition antiga não era
suportada). Power BI Desktop 2.160 (Microsoft Store) neste PC.

## Decisões e o que aconteceu

- **Gerador em Python** ([`tools/pbip/gerar_pbip.py`](../../tools/pbip/gerar_pbip.py)): lê os tipos das colunas no
  `information_schema`, escreve o modelo em TMDL (12 tabelas, 23 medidas com descrição, 16 relacionamentos, uma tabela
  desconectada para comparar os grãos de Syntetos-Boylan) e o relatório em PBIR (3 páginas, schemas públicos da
  Microsoft). `lineageTag` determinístico, para a geração não "mudar" o modelo à toa. `powerbi/MEDIDAS.md` sai da
  mesma lista das medidas. Três erros apareceram ao abrir no Desktop e foram corrigidos no gerador: `queryGroup` não
  declarado, vírgula antes do `in` no M e medida com o mesmo nome de uma coluna (`Unidades` × `unidades`; o Power BI
  não diferencia maiúsculas).
- **Conector: "Databricks" (`DatabricksMultiCloud.Catalogs`) com OAuth funcionou na Free Edition**, com o driver ADBC
  (`Implementation = "2.0"`). O Gabriel entrou com a conta dele na janela de login do Power BI; nenhum token foi criado.
  O conector "Azure Databricks" (`Databricks.Catalogs` + PAT) ficou disponível no parâmetro `Conector`, mas não foi
  preciso testar com token. Registro honesto: só um dos dois caminhos foi exercitado.
- **Uma fonte compartilhada** (`FonteMarts`, navegação até `workspace.m5_marts`) e cada tabela parte dela: trocar de
  conector é trocar um parâmetro.
- **Host e HTTP path** são parâmetros do Power Query com placeholders no repositório.
  [`tools/pbip-sanitize.ps1`](../../tools/pbip-sanitize.ps1) põe os valores reais só na máquina (`-Modo restaurar`), tira
  antes do commit (`-Modo sanitizar`) e confere (`-Modo verificar`, que também roda no `check-secrets`).
- **Import** a partir de marts agregados (o maior tem 55 mil linhas); o fato de 59 milhões de linhas nunca vai para o
  Power BI.
- **PDF, prints e vídeo automatizados.** "Publicar na Web" é bloqueado no tenant da UPE. O PDF sai do Desktop
  (Arquivo → Exportar → Exportar em PDF) por cliques na janela ([`tools/pbip/exportar_pdf.sh`](../../tools/pbip/exportar_pdf.sh)),
  e os prints 11–13 são renderizados a partir do PDF com PyMuPDF. O vídeo (80 s) é gravado por
  [`tools/pbip/gravar_video.py`](../../tools/pbip/gravar_video.py): o ffmpeg que vem com o Playwright não tem `gdigrab`
  nem o protocolo `pipe`, então capturo a área do relatório com o Pillow (8 quadros/s), gravo os JPEG num fluxo MJPEG
  temporário e codifico em VP9/WebM. A barra de título, que mostra o nome da conta, fica fora do recorte.

## Consequências

- O Desktop não grava o cache dos dados no PBIP sem salvar; a cada reabertura é preciso atualizar (a credencial
  OAuth fica guardada no Desktop, então não pede de novo).
- As coordenadas dos cliques valem para a janela de 1720×940 deste PC; em outra tela o PDF se exporta à mão em 1 minuto.

# Roteiro do vídeo do painel (gravado)

Arquivo: [powerbi/export/supply-chain-lakehouse.webm](../../powerbi/export/supply-chain-lakehouse.webm) (1min20, 950×654,
gravado em 01/12/2026 por `tools/pbip/gravar_video.py`). Sem áudio; para o LinkedIn, dá para narrar por cima com este roteiro.

| Tempo | Tela | O que dizer |
|---|---|---|
| 0:00 | Visão executiva | "Vendas diárias do M5, 3 estados, 10 lojas, 30 mil séries, modeladas com dbt no Databricks Free Edition." |
| 0:06 | Tendência por categoria (tooltip) | "Alimentos são 69% das unidades; a média móvel de 4 semanas vem do SQL, não do DAX." |
| 0:11 | Unidades por loja | "A CA_3 é a maior loja." |
| 0:16 | Clique em HOUSEHOLD na variação anual | "Clicar filtra a página inteira." |
| 0:27 | ABC-XYZ e intermitência | "73% das séries são intermitentes no dia, e elas carregam 49% do valor das séries A." |
| 0:37 | Barras de Syntetos-Boylan | "No grão semanal, metade das séries vira smooth: é o argumento para planejar por semana." |
| 0:42 | Dispersão ADI × CV² | "Cada ponto é uma série; os cortes 1,32 e 0,49 separam as classes." |
| 0:48 | Eventos, SNAP e preço | "O Natal zera as vendas, o Thanksgiving tira 37%." |
| 1:03 | SNAP por estado | "SNAP soma 30% aos alimentos em Wisconsin." |
| 1:08 | Elasticidade | "Correlação, não causa: o M5 não separa promoção de preço." |
| 1:13 | Volta à página 1 | "Repositório no GitHub, com o SQL explicado CTE por CTE." |

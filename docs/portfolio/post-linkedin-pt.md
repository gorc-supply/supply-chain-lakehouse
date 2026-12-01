# Post do LinkedIn (português)

> Imagem sugerida: `images/12-pbi-abc-xyz-intermitencia.png`. Vídeo opcional: `powerbi/export/supply-chain-lakehouse.webm`
> (narração em [roteiro-video.md](roteiro-video.md)). Os números citados estão em `docs/resultados/05-intermitencia.csv`
> e `docs/resultados/10-abc-por-intermitencia.csv`.

---

Quem planeja demanda sabe que não existe um método de previsão para o portfólio inteiro. Quis medir isso com dado
público.

Peguei o M5, as vendas diárias de 30 mil combinações item × loja do Walmart, e montei um lakehouse do zero no
Databricks Free Edition, com dbt e Power BI, sem gastar nada.

O resultado que mais me chamou atenção: no grão diário, 73% das séries têm demanda intermitente, e elas carregam 49%
do valor dos itens classe A. Justamente onde a média móvel e a suavização exponencial erram mais. Olhando por semana,
metade dessas séries vira demanda regular. Planejar a reposição por semana não é só conveniência; é o que torna o item
previsível.

No caminho: UNPIVOT do formato largo com macro do dbt, fato incremental com merge (59 milhões de linhas), window
functions para ABC, XYZ e Syntetos-Boylan, 99 testes rodando a cada build e um Power BI gerado como código.

E deixei 30 exercícios de SQL em cima das mesmas tabelas, porque o objetivo era ficar bom em SQL, não só ter o
repositório.

https://github.com/gorc-supply/supply-chain-lakehouse

#SupplyChain #PlanejamentoDeDemanda #SQL #dbt #Databricks #PowerBI

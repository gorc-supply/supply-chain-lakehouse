{% docs __overview__ %}
# Supply Chain Lakehouse

Vendas diárias do **M5 Forecasting – Accuracy** (Walmart, Kaggle) num lakehouse da **Databricks Free Edition**,
modeladas com **dbt** para responder perguntas de planejamento de demanda: o que concentra valor (ABC), o que é
previsível (XYZ), que padrão de demanda cada série tem (Syntetos-Boylan), quanto eventos, SNAP e preço mexem
no volume, e uma entrada pronta para o Forecast Lab.

Camadas: `m5_raw` (bronze, fiel à fonte) → `m5_staging` (limpa, tipada, recortada, em formato longo) →
`m5_intermediate` (regras reutilizáveis) → `m5_marts` (estrela e marts de consumo).

**O M5 não tem estoque.** Venda zero pode ser falta de demanda ou falta de produto na gôndola (demanda
censurada); o dataset não diz qual. Indicadores que dependeriam de estoque só existem simulados, com prefixo `sim_`.

Repositório: https://github.com/gorc-supply/supply-chain-lakehouse
{% enddocs %}

{% docs raw_calendar %}
`calendar.csv` do M5, carregado sem transformação: um registro por dia de 29/01/2011 (d_1) a 19/06/2016 (d_1969),
com a semana Walmart (`wm_yr_wk`), até dois eventos por dia e as flags de SNAP por estado.
{% enddocs %}

{% docs raw_sell_prices %}
`sell_prices.csv` do M5: preço de venda por loja, item e semana Walmart. Só existe preço nas semanas em que o
item estava à venda na loja, então a ausência de preço também indica item ainda não lançado.
{% enddocs %}

{% docs raw_sales_train %}
Vendas diárias em unidades por item e loja do M5, em formato largo (uma coluna `d_N` por dia). São 30.490 séries
(3.049 itens × 10 lojas).
{% enddocs %}

{% docs metrica_adi %}
**ADI (Average Demand Interval)**: intervalo médio, em períodos (dias ou semanas), entre duas vendas não nulas
consecutivas, contado a partir da primeira venda da série. ADI = 1 significa venda em todo período; ADI = 7 no
grão diário, uma venda por semana em média. Fórmula: `AVG(periodo_n - periodo_(n-1))` sobre os períodos com
venda > 0. Corte de Syntetos-Boylan: 1,32.
{% enddocs %}

{% docs metrica_cv2 %}
**CV² (coeficiente de variação ao quadrado)** dos tamanhos de demanda **não nulos**:
`(STDDEV_POP(unidades) / AVG(unidades))²`, só nos períodos com venda > 0. Mede o quanto o tamanho de cada venda
varia, separado da frequência (que é o ADI). Corte de Syntetos-Boylan: 0,49.
{% enddocs %}

{% docs metrica_syntetos_boylan %}
**Classificação de Syntetos-Boylan** (Syntetos, Boylan e Croston, 2005), pelos cortes ADI = 1,32 e CV² = 0,49:
`smooth` (regular: métodos clássicos funcionam), `erratic` (frequente, mas de tamanho variável), `intermittent`
(esparsa, tamanho estável: Croston/SBA), `lumpy` (esparsa e variável: a mais difícil; SBA, TSB ou agregação
temporal). `sem_historico` quando há menos de duas vendas. Os cortes são convenção (vars `sb_corte_adi` e
`sb_corte_cv2`), não lei.
{% enddocs %}

{% docs metrica_abc %}
**Classe ABC** por valor: valor = Σ(unidades × preço) nas últimas `abc_janela_semanas` semanas (padrão 52) da
série, dentro de cada loja. As séries são ordenadas do maior para o menor valor e recebem a participação
acumulada; A até 80%, B até 95%, C no resto (vars `abc_limite_a` e `abc_limite_b`). A série que cruza o limite
fica na classe de cima.
{% enddocs %}

{% docs metrica_xyz %}
**Classe XYZ** por previsibilidade: coeficiente de variação (`STDDEV_POP / AVG`) da demanda **semanal** nas mesmas
52 semanas do ABC, contando as semanas com zero (desde a primeira venda). X ≤ 0,5, Y ≤ 1,0, Z acima (vars
`xyz_limite_x` e `xyz_limite_y`). CV nulo (média zero) vira Z.
{% enddocs %}

{% docs metrica_uplift_evento %}
**Uplift de evento**: `unidades_no_dia_do_evento / linha_de_base - 1`, onde a linha de base é a média das
unidades no **mesmo dia da semana** nas `uplift_semanas_base` (padrão 4) semanas anteriores **sem evento**.
Comparar com o mesmo dia da semana tira o efeito do dia da semana; excluir dias de evento evita que um feriado
contamine a base do outro.
{% enddocs %}

{% docs metrica_elasticidade %}
**Elasticidade de arco aproximada**: variação percentual da média semanal de unidades nas 4 semanas depois contra
as 4 semanas antes de uma mudança de preço, dividida pela variação percentual do preço, as duas pelo ponto
médio: `((Q2-Q1)/((Q2+Q1)/2)) / ((P2-P1)/((P2+P1)/2))`. **É correlação, não causa**: promoções, sazonalidade
e lançamentos acontecem junto com as mudanças de preço e o M5 não permite separar.
{% enddocs %}

{% docs metrica_indice_dia_semana %}
**Índice de dia da semana**: média de unidades no dia da semana dividida pela média de todos os dias, no mesmo
estado e categoria. 1,20 = 20% acima de um dia médio.
{% enddocs %}

{% docs metrica_efeito_snap %}
**Efeito SNAP**: média diária de unidades nos dias com SNAP dividida pela média nos dias sem SNAP, menos 1,
calculada por dia da semana e depois promediada (para o calendário do SNAP não se confundir com o fim de semana).
Atenção: os dias de SNAP são os mesmos todo mês (primeira metade), então o efeito também carrega o efeito de
"começo do mês".
{% enddocs %}

{% docs aviso_sem_estoque %}
O M5 não tem dado de estoque. Venda zero pode ser falta de demanda ou ruptura (demanda censurada).
{% enddocs %}

# Medidas DAX

Geradas junto com o modelo por [`tools/pbip/gerar_pbip.py`](../tools/pbip/gerar_pbip.py); a descrição de cada uma também está
dentro do modelo (aparece no Power BI ao passar o mouse). O padrão geral: o trabalho pesado (windows, classificações,
linhas de base) é feito no SQL/dbt, e o DAX só agrega o que já vem pronto, respeitando o filtro do usuário.

## Demanda

### Unidades vendidas

**O que mede:** Unidades vendidas no contexto do filtro.

Tabela: `Demanda semanal` · formato: `#,0`

```dax
SUM ( 'Demanda semanal'[unidades] )
```

**Por que assim:** Soma simples sobre o mart agregado; a agregação pesada já foi feita no dbt.

### Receita total

**O que mede:** Receita (unidades × preço da semana), em dólares.

Tabela: `Demanda semanal` · formato: `\$#,0`

```dax
SUM ( 'Demanda semanal'[receita] )
```

**Por que assim:** Idem.

### Unidades (média móvel 4s)

**O que mede:** Soma das médias móveis de 4 semanas de cada loja e categoria (média móvel calculada no SQL).

Tabela: `Demanda semanal` · formato: `#,0`

```dax
SUM ( 'Demanda semanal'[media_movel_4s] )
```

**Por que assim:** A média móvel é aditiva entre lojas e categorias (média de somas = soma de médias com a mesma janela), então somar no DAX é correto e evita refazer a window aqui.

### Variação contra o ano anterior

**O que mede:** Unidades contra as mesmas semanas 52 semanas antes, só nas semanas que têm ano anterior.

Tabela: `Demanda semanal` · formato: `+0.0%;-0.0%;0.0%`

```dax
VAR base = SUM ( 'Demanda semanal'[unidades_ano_anterior] )
VAR atual = SUMX ( FILTER ( 'Demanda semanal', NOT ISBLANK ( 'Demanda semanal'[unidades_ano_anterior] ) ), 'Demanda semanal'[unidades] )
RETURN DIVIDE ( atual - base, base )
```

**Por que assim:** Compara só as semanas com base (FILTER + NOT ISBLANK); sem isso o primeiro ano entraria no numerador sem base e inflaria a variação. DIVIDE evita divisão por zero.

### Lojas ativas

**O que mede:** Lojas com venda no contexto.

Tabela: `Demanda semanal` · formato: `0`

```dax
DISTINCTCOUNT ( 'Demanda semanal'[loja_id] )
```

**Por que assim:** DISTINCTCOUNT na tabela de fato respeita os filtros de categoria e estado.

## Classificação

### Séries

**O que mede:** Quantidade de séries (item × loja).

Tabela: `ABC XYZ` · formato: `#,0`

```dax
COUNTROWS ( 'ABC XYZ' )
```

**Por que assim:** COUNTROWS conta linhas do grão série; não depende de coluna.

### Valor 52 semanas

**O que mede:** Receita das últimas 52 semanas completas.

Tabela: `ABC XYZ` · formato: `\$#,0`

```dax
SUM ( 'ABC XYZ'[valor_janela] )
```

**Por que assim:** Soma simples.

### % do valor

**O que mede:** Fatia do valor que a célula ABC/XYZ representa, mantendo os filtros de loja e categoria.

Tabela: `ABC XYZ` · formato: `0.0%`

```dax
DIVIDE ( [Valor 52 semanas], CALCULATE ( [Valor 52 semanas], REMOVEFILTERS ( 'ABC XYZ'[classe_abc], 'ABC XYZ'[classe_xyz], 'ABC XYZ'[classe_abc_xyz] ) ) )
```

**Por que assim:** REMOVEFILTERS só nas colunas de classe: o denominador continua respeitando loja, estado e categoria. ALL na tabela inteira quebraria esses filtros.

### % das séries

**O que mede:** Fatia das séries que a célula representa.

Tabela: `ABC XYZ` · formato: `0.0%`

```dax
DIVIDE ( [Séries], CALCULATE ( [Séries], REMOVEFILTERS ( 'ABC XYZ'[classe_abc], 'ABC XYZ'[classe_xyz], 'ABC XYZ'[classe_abc_xyz] ) ) )
```

**Por que assim:** Mesmo padrão do % do valor.

## Intermitência

### Séries no grão diário

**O que mede:** Séries em cada classe de Syntetos-Boylan calculada no grão diário.

Tabela: `Intermitência` · formato: `#,0`

```dax
VAR classe = SELECTEDVALUE ( 'Classes de demanda'[classe] )
RETURN CALCULATE ( COUNTROWS ( 'Intermitência' ), 'Intermitência'[classe_sb_diaria] = classe )
```

**Por que assim:** A tabela 'Classes de demanda' é desconectada: o eixo do gráfico vem dela e cada medida filtra uma coluna diferente (diária ou semanal). Assim as duas classificações ficam lado a lado no mesmo eixo, coisa que um relacionamento só não permite.

### Séries no grão semanal

**O que mede:** Séries em cada classe de Syntetos-Boylan no grão semanal.

Tabela: `Intermitência` · formato: `#,0`

```dax
VAR classe = SELECTEDVALUE ( 'Classes de demanda'[classe] )
RETURN CALCULATE ( COUNTROWS ( 'Intermitência' ), 'Intermitência'[classe_sb_semanal] = classe )
```

**Por que assim:** Mesmo padrão da anterior.

### % no grão diário

**O que mede:** Fatia das séries em cada classe, grão diário.

Tabela: `Intermitência` · formato: `0.0%`

```dax
DIVIDE ( [Séries no grão diário], COUNTROWS ( 'Intermitência' ) )
```

**Por que assim:** COUNTROWS sem o filtro da classe vira o total do contexto (loja, categoria).

### % no grão semanal

**O que mede:** Fatia das séries em cada classe, grão semanal.

Tabela: `Intermitência` · formato: `0.0%`

```dax
DIVIDE ( [Séries no grão semanal], COUNTROWS ( 'Intermitência' ) )
```

**Por que assim:** Idem.

### ADI médio

**O que mede:** Intervalo médio entre vendas, em dias.

Tabela: `Intermitência` · formato: `0.00`

```dax
AVERAGE ( 'Intermitência'[adi_diario] )
```

**Por que assim:** Média simples por série.

### CV² médio

**O que mede:** CV² médio dos tamanhos de venda não nulos.

Tabela: `Intermitência` · formato: `0.00`

```dax
AVERAGE ( 'Intermitência'[cv2_diario] )
```

**Por que assim:** Média simples por série.

## Sazonalidade

### Índice do dia da semana

**O que mede:** Média do índice de dia da semana (1,00 = dia médio).

Tabela: `Dia da semana` · formato: `0.00`

```dax
AVERAGE ( 'Dia da semana'[indice_dia_semana] )
```

**Por que assim:** AVERAGE porque o índice é razão: somar índices de estados diferentes não tem sentido; a média dá o índice típico.

## Eventos

### Uplift médio

**O que mede:** Uplift médio dos dias com evento contra o mesmo dia da semana nas 4 semanas anteriores sem evento.

Tabela: `Eventos` · formato: `+0.0%;-0.0%;0.0%`

```dax
AVERAGE ( 'Eventos'[uplift_pct] )
```

**Por que assim:** Média das ocorrências (cada ano, estado e categoria pesa igual), não a razão das somas, para um estado grande não dominar.

### Uplift (8 maiores e 8 menores)

**O que mede:** Uplift médio só dos 8 eventos que mais aumentam e dos 8 que mais derrubam a venda; os do meio ficam em branco.

Tabela: `Eventos` · formato: `+0.0%;-0.0%;0.0%`

```dax
VAR posicao = RANKX ( ALLSELECTED ( 'Eventos'[evento_nome] ), [Uplift médio], , DESC )
VAR total = COUNTROWS ( ALLSELECTED ( 'Eventos'[evento_nome] ) )
RETURN IF ( posicao <= 8 || posicao > total - 8, [Uplift médio] )
```

**Por que assim:** RANKX sobre ALLSELECTED ranqueia os eventos visíveis no filtro atual; devolver BLANK para o meio faz o gráfico omitir essas barras, sem filtro Top N fixo no visual. Com 30 eventos, o gráfico inteiro não cabia sem rolagem.

### Ocorrências

**O que mede:** Dias com evento × estado × categoria.

Tabela: `Eventos` · formato: `#,0`

```dax
COUNTROWS ( 'Eventos' )
```

**Por que assim:** COUNTROWS.

## SNAP

### Efeito SNAP

**O que mede:** Diferença média de vendas nos dias com SNAP contra dias sem SNAP, no mesmo dia da semana.

Tabela: `SNAP` · formato: `+0.0%;-0.0%;0.0%`

```dax
AVERAGE ( 'SNAP'[efeito_snap_pct] )
```

**Por que assim:** AVERAGE de uma razão já calculada no SQL.

## Preço

### Mudanças de preço

**O que mede:** Semanas em que o preço mudou 5% ou mais.

Tabela: `Preço e volume` · formato: `#,0`

```dax
COUNTROWS ( 'Preço e volume' )
```

**Por que assim:** COUNTROWS.

### Elasticidade mediana

**O que mede:** Mediana da elasticidade de arco aproximada. Correlação, não causa.

Tabela: `Preço e volume` · formato: `0.00`

```dax
MEDIAN ( 'Preço e volume'[elasticidade_arco] )
```

**Por que assim:** MEDIAN e não AVERAGE: a elasticidade explode quando o volume de base é pequeno e a média vira refém dos extremos.

### Variação de volume mediana

**O que mede:** Mediana da variação do volume semanal (4 semanas depois contra 4 antes).

Tabela: `Preço e volume` · formato: `+0.0%;-0.0%;0.0%`

```dax
MEDIAN ( 'Preço e volume'[variacao_volume_pct] )
```

**Por que assim:** MEDIAN pelo mesmo motivo.

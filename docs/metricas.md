# Glossário de métricas

Cada métrica com definição, fórmula, grão, filtros e onde está no código. Os limiares são **convenções** do
mercado (e minhas), configuráveis por `var` no [`dbt_project.yml`](../dbt/dbt_project.yml), não leis. A mesma
descrição aparece no site do dbt docs pelos *docs blocks* de [`dbt/models/docs.md`](../dbt/models/docs.md).

Filtro comum a quase tudo: **só a partir da primeira venda da série** (`NOT antes_lancamento`). Os zeros antes do
lançamento do item na loja não são demanda zero; deixá-los na conta infla o ADI e o CV.

> O M5 não tem estoque. Venda zero pode ser demanda zero ou ruptura (demanda censurada), e nenhuma métrica aqui
> consegue separar as duas coisas.

## Demanda

| Métrica | Definição | Fórmula | Grão | Onde |
|---|---|---|---|---|
| Unidades | Unidades vendidas | `SUM(unidades)` | dia, semana | `fct_vendas_diarias`, `int_m5__vendas_semanais` |
| Receita | Unidades × preço da semana | `unidades * preco_venda` | dia → somada | `int_m5__vendas_diarias_enriquecidas` |
| Média móvel 4s / 13s | Média das últimas 4 (13) semanas, incluindo a atual | `AVG(unidades) OVER (PARTITION BY serie_id ORDER BY semana_walmart ROWS BETWEEN 3 PRECEDING AND CURRENT ROW)` | série × semana | `mart_demanda_semanal`; a de 13 fica nula até a janela encher |
| Variação semanal | Contra a semana anterior | `(unidades - LAG(unidades)) / NULLIF(LAG(unidades), 0)` | série × semana | `mart_demanda_semanal` |
| Acumulado no ano | Unidades do ano até a semana | `SUM(unidades) OVER (PARTITION BY serie_id, ano_semana ORDER BY semana_walmart ROWS UNBOUNDED PRECEDING)` | série × semana | `mart_demanda_semanal` |
| Variação contra o ano anterior | Mesma semana 52 semanas antes | `LAG(unidades, 52)` | loja × categoria × semana | `mart_demanda_semanal_categoria` |

## Classificação

| Métrica | Definição | Fórmula | Grão / filtros | Onde |
|---|---|---|---|---|
| **ABC** | Concentração de valor | valor = Σ receita nas últimas `abc_janela_semanas` (52) semanas completas; ordena do maior para o menor dentro da loja; participação acumulada **até a série anterior** < 0,80 → A, < 0,95 → B, resto C | série, dentro da loja | macro `classe_abc()`, `mart_abc_xyz` |
| **XYZ** | Previsibilidade | CV = `STDDEV_POP(unidades semanais) / AVG(...)` nas mesmas 52 semanas, com as semanas de zero; ≤ 0,5 X, ≤ 1,0 Y, resto Z; CV nulo → Z | série | macros `coef_variacao()` e `classe_xyz()`, `mart_abc_xyz` |
| **ADI** | Intervalo médio entre vendas não nulas | `AVG(data - LAG(data))` sobre os períodos com venda > 0 | série; diário (dias) e semanal (semanas) | `mart_intermitencia` |
| **CV²** | Variabilidade do tamanho da venda | `(STDDEV_POP / AVG)²` só dos períodos com venda > 0 | série; diário e semanal | `mart_intermitencia` |
| **Syntetos-Boylan** | Padrão de demanda | ADI < 1,32 e CV² < 0,49 smooth; ADI < 1,32 e CV² ≥ 0,49 erratic; ADI ≥ 1,32 e CV² < 0,49 intermittent; senão lumpy; < 2 vendas → sem_historico | série; grão da var `intermitencia_grao` (padrão diário) | macro `classe_syntetos_boylan()`, `mart_intermitencia` |

Por que importam juntas: ABC diz **quanto esforço** a série merece (revisão, nível de serviço), XYZ e
Syntetos-Boylan dizem **qual método** de forecast faz sentido. Uma série A-lumpy é cara e difícil; método clássico
(média móvel, suavização exponencial) vai errar nela, e Croston/SBA/TSB ou agregação temporal tendem a ir melhor.

## Eventos, SNAP e preço

| Métrica | Definição | Fórmula | Grão / filtros | Onde |
|---|---|---|---|---|
| Índice de dia da semana | Peso do dia da semana | `AVG(unidades do dia da semana) / média das 7 médias` | estado × categoria × dia da semana; sem dias de loja fechada | `mart_sazonalidade_dia_semana` |
| Uplift de evento | Quanto o dia do evento difere do normal | `unidades / linha_de_base - 1`; base = média do mesmo dia da semana nas `uplift_semanas_base` (4) semanas anteriores **sem evento** (window `ROWS BETWEEN 4 PRECEDING AND 1 PRECEDING` na partição do dia da semana) | estado × categoria × dia com evento; exige ≥ 2 dias na base | `mart_uplift_eventos` |
| Efeito SNAP | Diferença nos dias com benefício SNAP | média com SNAP / média sem SNAP - 1, calculado **dentro de cada dia da semana** e depois a média dos 7 | estado × categoria; sem dias de evento e de loja fechada | `mart_efeito_snap` |
| Elasticidade de arco aproximada | Resposta do volume ao preço | `((Q2-Q1)/((Q2+Q1)/2)) / ((P2-P1)/((P2+P1)/2))`; Q = média semanal 4 semanas antes (Q1) e a partir da mudança (Q2) | série × semana com mudança de preço ≥ `preco_mudanca_minima` (5%); janelas cheias | macro `elasticidade_arco()`, `mart_preco_volume` |

A elasticidade aqui é **correlação, não causa**: promoção, sazonalidade e lançamento acontecem junto com as
mudanças de preço e o M5 não tem como separar. O efeito SNAP também carrega o efeito "começo do mês" (os dias de
SNAP são sempre na primeira metade do mês).

## Simulado

| Métrica | Definição | Fórmula | Premissas | Onde |
|---|---|---|---|---|
| `sim_estoque_seguranca_unidades` | Estoque de segurança teórico | `z × σ_diário × √LT` | `sim_lead_time_dias` = 7, `sim_nivel_servico_z` = 1,65 (≈ 95%), lead time fixo, demanda ≈ normal | `sim_estoque_seguranca`; `sim_formula_adequada` = falso para intermittent/lumpy |

**Não é dado real de estoque.** Existe só para mostrar como a classe de demanda muda a política.

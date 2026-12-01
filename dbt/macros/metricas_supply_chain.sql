{#- Macros das métricas de classificação. Limiares vêm das vars do dbt_project.yml (convenções, não lei). -#}

{#-
    Coeficiente de variação populacional: desvio padrão / média.
    Devolve NULL quando a média é zero ou nula (série sem demanda no período), em vez de dividir por zero.
-#}
{% macro coef_variacao(coluna) -%}
    STDDEV_POP({{ coluna }}) / NULLIF(AVG({{ coluna }}), 0)
{%- endmacro %}

{#-
    Classe ABC a partir da participação acumulada (0 a 1) do valor, com a série ordenada do maior para o menor.
    Usa a participação acumulada ATÉ A SÉRIE ANTERIOR, para que a série que cruza o limite fique na classe de cima
    (com isso a primeira série é sempre A, mesmo que sozinha passe de 80%).
-#}
{% macro classe_abc(participacao_acumulada_anterior) -%}
    CASE
        WHEN {{ participacao_acumulada_anterior }} < {{ var('abc_limite_a') }} THEN 'A'
        WHEN {{ participacao_acumulada_anterior }} < {{ var('abc_limite_b') }} THEN 'B'
        ELSE 'C'
    END
{%- endmacro %}

{#- Classe XYZ pelo CV da demanda. CV nulo (sem demanda) cai em Z: não dá para prever o que não tem histórico. -#}
{% macro classe_xyz(cv) -%}
    CASE
        WHEN {{ cv }} IS NULL THEN 'Z'
        WHEN {{ cv }} <= {{ var('xyz_limite_x') }} THEN 'X'
        WHEN {{ cv }} <= {{ var('xyz_limite_y') }} THEN 'Y'
        ELSE 'Z'
    END
{%- endmacro %}

{#-
    Classificação de Syntetos-Boylan (Syntetos, Boylan e Croston, 2005) pelos cortes ADI = 1,32 e CV² = 0,49:
      smooth       ADI < 1,32 e CV² < 0,49   demanda regular
      erratic      ADI < 1,32 e CV² >= 0,49  frequente, mas com tamanho muito variável
      intermittent ADI >= 1,32 e CV² < 0,49  esparsa, tamanho estável
      lumpy        ADI >= 1,32 e CV² >= 0,49 esparsa e de tamanho variável
    Sem ADI (menos de duas vendas) a série fica 'sem_historico'.
-#}
{% macro classe_syntetos_boylan(adi, cv2) -%}
    CASE
        WHEN {{ adi }} IS NULL OR {{ cv2 }} IS NULL THEN 'sem_historico'
        WHEN {{ adi }} < {{ var('sb_corte_adi') }} AND {{ cv2 }} < {{ var('sb_corte_cv2') }} THEN 'smooth'
        WHEN {{ adi }} < {{ var('sb_corte_adi') }} THEN 'erratic'
        WHEN {{ cv2 }} < {{ var('sb_corte_cv2') }} THEN 'intermittent'
        ELSE 'lumpy'
    END
{%- endmacro %}

{#- Elasticidade de arco (ponto médio): variação % da quantidade / variação % do preço. Correlação, não causa. -#}
{% macro elasticidade_arco(q_antes, q_depois, p_antes, p_depois) -%}
    (({{ q_depois }} - {{ q_antes }}) / NULLIF(({{ q_depois }} + {{ q_antes }}) / 2, 0))
    / NULLIF(({{ p_depois }} - {{ p_antes }}) / NULLIF(({{ p_depois }} + {{ p_antes }}) / 2, 0), 0)
{%- endmacro %}

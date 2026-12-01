{#-
    Devolve a lista das colunas de dia (d_1, d_2, ..., d_N) de uma relação larga do M5, lida do próprio
    catálogo (adapter.get_columns_in_relation), em ordem numérica. Assim o unpivot não depende de uma lista
    fixa: o arquivo validation tem d_1..d_1913 e o evaluation d_1..d_1941.
    Durante o parse (execute = false) não há conexão; devolve só d_1 para o SQL compilar.
-#}
{% macro colunas_dias_m5(relacao) %}
    {%- if not execute -%}
        {{ return(['d_1']) }}
    {%- endif -%}
    {%- set dias = [] -%}
    {%- for coluna in adapter.get_columns_in_relation(relacao) -%}
        {%- if modules.re.match('^d_[0-9]+$', coluna.name | lower) -%}
            {%- do dias.append(coluna.name | lower) -%}
        {%- endif -%}
    {%- endfor -%}
    {{ return(ordenar_dias_m5(dias)) }}
{% endmacro %}

{% macro ordenar_dias_m5(dias) %}
    {%- set pares = [] -%}
    {%- for d in dias -%}
        {%- do pares.append((d[2:] | int, d)) -%}
    {%- endfor -%}
    {%- set ordenados = [] -%}
    {%- for _, d in pares | sort -%}
        {%- do ordenados.append(d) -%}
    {%- endfor -%}
    {{ return(ordenados) }}
{% endmacro %}

{#-
    UNPIVOT do formato largo (uma coluna por dia) para o longo (uma linha por série e dia).
    Gera: <relacao> UNPIVOT (<valor> FOR <nome> IN (d_1, d_2, ...)).
-#}
{% macro unpivot_dias_m5(relacao_colunas, coluna_valor='unidades', coluna_nome='dia_m5') %}
    {%- set dias = colunas_dias_m5(relacao_colunas) -%}
    UNPIVOT ({{ coluna_valor }} FOR {{ coluna_nome }} IN (
        {%- for d in dias %}
        {{ d }}{{ ',' if not loop.last }}
        {%- endfor %}
    ))
{% endmacro %}

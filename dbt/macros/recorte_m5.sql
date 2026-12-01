{#-
    Filtro do recorte de dados (ADR-001), aplicado no staging ANTES do unpivot.
    var m5_estados: lista de estados (padrão ['CA']); var m5_lojas: lista de lojas (vazia = todas).
-#}
{% macro filtro_recorte_m5(coluna_estado='state_id', coluna_loja='store_id') -%}
    {%- set estados = var('m5_estados') -%}
    {%- set lojas = var('m5_lojas', []) -%}
    {{ coluna_estado }} IN ({% for e in estados %}'{{ e }}'{{ ', ' if not loop.last }}{% endfor %})
    {%- if lojas | length > 0 %}
    AND {{ coluna_loja }} IN ({% for l in lojas %}'{{ l }}'{{ ', ' if not loop.last }}{% endfor %})
    {%- endif %}
{%- endmacro %}

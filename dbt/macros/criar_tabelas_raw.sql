{#-
    Cria (ou recria) as tabelas raw do M5 a partir dos arquivos do volume, com read_files().
    Bronze fiel à fonte: todas as colunas do CSV, sem filtro, mais duas colunas técnicas:
      _arquivo_origem  caminho do arquivo no volume (_metadata.file_path)
      _carregado_em    instante da carga (é o que a freshness das sources mede)
    Os arquivos podem estar como .csv ou .csv.gz (o read_files descompacta gzip sozinho).

    Uso: dbt run-operation criar_tabelas_raw
         dbt run-operation criar_tabelas_raw --args '{tabelas: [calendar]}'
-#}
{% macro criar_tabelas_raw(tabelas=none, schema_raw='m5_raw', volume='arquivos') %}
    {%- set arquivos = {
        'calendar': 'calendar.csv*',
        'sell_prices': 'sell_prices.csv*',
        'sales_train_validation': 'sales_train_validation.csv*',
        'sales_train_evaluation': 'sales_train_evaluation.csv*',
    } -%}
    {%- set comentarios = {
        'calendar': 'M5 calendar.csv: um registro por dia (d_1...d_1969), semana Walmart, eventos e flags SNAP por estado.',
        'sell_prices': 'M5 sell_prices.csv: preço de venda semanal por loja e item (chave store_id, item_id, wm_yr_wk).',
        'sales_train_validation': 'M5 sales_train_validation.csv: vendas diárias em unidades, formato largo, d_1 a d_1913.',
        'sales_train_evaluation': 'M5 sales_train_evaluation.csv: vendas diárias em unidades, formato largo, d_1 a d_1941.',
    } -%}
    {%- set base = '/Volumes/' ~ target.catalog ~ '/' ~ schema_raw ~ '/' ~ volume -%}
    {%- for tabela, padrao in arquivos.items() if (tabelas is none or tabela in tabelas) -%}
        {%- set sql -%}
            CREATE OR REPLACE TABLE {{ target.catalog }}.{{ schema_raw }}.{{ tabela }}
            COMMENT '{{ comentarios[tabela] }}'
            AS
            SELECT
                *,
                _metadata.file_path AS _arquivo_origem,
                CURRENT_TIMESTAMP() AS _carregado_em
            FROM READ_FILES(
                '{{ base }}/{{ padrao }}',
                format => 'csv',
                header => TRUE,
                inferSchema => TRUE
            )
        {%- endset -%}
        {%- do log('criando ' ~ schema_raw ~ '.' ~ tabela ~ ' a partir de ' ~ padrao, info=True) -%}
        {%- do run_query(sql) -%}
        {%- set n = run_query('SELECT COUNT(*) FROM ' ~ target.catalog ~ '.' ~ schema_raw ~ '.' ~ tabela).columns[0].values()[0] -%}
        {%- do log('  ' ~ tabela ~ ': ' ~ n ~ ' linhas', info=True) -%}
    {%- endfor -%}
{% endmacro %}

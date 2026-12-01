# Padrão de SQL do projeto

O `sqlfluff` (4.5, dialeto `databricks`, configurado em [`.sqlfluff`](../.sqlfluff)) confere quase tudo isto no CI. O
que ele não pega fica como convenção de revisão.

## Formatação

- **Palavras-chave, funções, tipos e literais em MAIÚSCULAS** (`SELECT`, `SUM()`, `DECIMAL`, `TRUE`, `NULL`);
  identificadores em minúsculas e `snake_case`.
- **Vírgula no fim da linha** (trailing), uma coluna por linha no `SELECT` final.
- Indentação de 4 espaços. `JOIN` no mesmo nível do `FROM`; a condição do `ON` indentada embaixo.
- Linhas de até 120 caracteres.

## Nomes

- Tudo em português, menos o que vem do M5 e não muda de sentido (`item_id`, `serie_id`).
- Prefixos de camada: `stg_m5__` (um modelo por fonte), `int_m5__`, `dim_`, `fct_`, `mart_` e `sim_` para tudo que é simulado.
- Datas são `data_*`; quantidades são `unidades_*`; percentuais terminam em `_pct` e ficam em fração (0,25 = 25%).
- Booleanos afirmam algo: `tem_evento`, `snap_ativo`, `antes_lancamento`, `semana_completa`.

## Aliases

- **Sempre explícitos com `AS`**, para tabela e para coluna.
- Nada de alias de uma letra: o alias é o nome da CTE ou da tabela (`vendas.loja_id`, `calendario.data`).
  Em junção com a mesma tabela duas vezes, o alias diz o papel (`fato_atual`).

## CTEs

- **Primeiro as CTEs de import** (`SELECT * FROM {{ ref(...) }}`), uma por dependência, no topo. Depois as CTEs de
  lógica, cada uma com **um nome que conta o passo** (`vendas_largas_no_recorte`, `participacao_acumulada`,
  `linha_de_base`), e um `SELECT` final curto.
- Uma CTE faz uma coisa. Se o nome precisar de "e", provavelmente são duas.
- Nada de subconsulta aninhada quando uma CTE com nome deixa mais claro. Exceção: subconsulta escalar curta
  (`SELECT MAX(data) FROM {{ this }}`).

## Window functions

- Sempre com `PARTITION BY` e `ORDER BY` explícitos e **frame explícito** quando a ordem importa
  (`ROWS BETWEEN 3 PRECEDING AND CURRENT ROW`). O frame padrão com `ORDER BY` é `RANGE ... CURRENT ROW`, que
  agrupa empates e já me deu resultado diferente do esperado.
- Desempate determinístico no `ORDER BY` (`valor_janela DESC, serie_id ASC`) para `ROW_NUMBER`/`NTILE` darem o
  mesmo resultado a cada execução.
- `QUALIFY` quando o filtro é sobre o resultado de uma window; subconsulta só se precisar reaproveitar a coluna.

## Regras de dados

- Divisão sempre com `NULLIF(denominador, 0)`.
- Dinheiro em `DECIMAL(p, 2)`; métricas em `DECIMAL(12, 4)`; nada de `DOUBLE` no resultado final.
- Limiares e janelas nunca fixos no SQL: vêm de `var()` (ver [metricas.md](metricas.md)).

## Comentários

- Todo modelo começa com um comentário dizendo **a pergunta** que ele responde e o **grão**.
- Comentário explica *por que*, não *o que*.

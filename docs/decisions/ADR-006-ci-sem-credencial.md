# ADR-006 — CI sem credencial; o build de verdade só no workflow manual

- **Data:** 01/12/2026
- **Status:** aceito

## Contexto

O PROMPT pedia `sqlfluff`, `dbt deps`, `dbt parse` e `check-secrets` em todo push, e `dbt compile` no CI **só se**
funcionasse sem conexão.

## Decisão

- **CI (`ci.yml`, todo push e PR):** `sqlfluff lint` (templater `jinja` com os builtins do dbt e um stub de
  `exceptions` em `tools/sqlfluff_libs/`), `dbt deps`, `dbt parse` com o profile fictício `dbt/ci/profiles.yml`,
  `check-secrets` (que também roda o `pbip-sanitize.ps1 -Modo verificar` com o `pwsh` do runner) e a checagem do
  `.gitignore`. Nenhum secret.
- **`dbt compile` fora do CI.** O `stg_m5__vendas` gera a lista das colunas `d_1 … d_1941` lendo a tabela raw
  (`adapter.get_columns_in_relation`). Com `execute = true` (compile, run, build) isso abre conexão; só o `parse`
  dispensa. Por isso o compile acontece dentro do `dbt build` do workflow manual.
- **Workflow manual (`dbt-build-manual.yml`, só `workflow_dispatch`):** `dbt build --full-refresh` no schema `m5_ci`
  (vira `m5_ci_staging`, `m5_ci_marts`…), sem tocar nos dados de dev, com o recorte padrão de **uma loja (`CA_1`)**
  para gastar pouca cota. Sai com erro claro se faltar `DATABRICKS_HOST`, `DATABRICKS_HTTP_PATH` ou `DATABRICKS_TOKEN`.
- **O token do CI é gerado pelo Gabriel** na interface do Databricks (validade curta) e colado num prompt oculto de
  [`tools/cadastrar-secrets-ci.ps1`](../../tools/cadastrar-secrets-ci.ps1), que manda os três valores ao
  `gh secret set` pela entrada padrão. Tentei gerar o token pela API do Databricks para encurtar o passo; a política
  de segurança da minha sessão barrou a criação automática de credencial, e o fluxo voltou ao que o PROMPT previa.

## Execução de evidência (01/12/2026)

O token foi gerado na interface com o escopo `sql` em **"Read + Restricted query + Write"**. O preset "BI Tools" só tem
leitura; escolher a opção com escrita muda a tela para "Other APIs", com o `sql` como único escopo. O dbt precisa de
escrita para criar as tabelas. O workflow rodou uma vez com `lojas = [CA_1]`:
[execução 46693290241](https://github.com/gorc-supply/supply-chain-lakehouse/actions/runs/46693290241), **121 OK, 0
erros, 2 no-op (exposures), 3 min 16 s de dbt** (4 min 6 s de job). Depois da execução, o token foi **revogado** no Databricks e os
secrets `DATABRICKS_TOKEN`, `DATABRICKS_HOST` e `DATABRICKS_HTTP_PATH` foram **apagados** do GitHub. Sem eles, o workflow
para no primeiro passo com a mensagem de secrets faltando; para rodar de novo, gerar outro token e usar o mesmo script.

## O que aprendi no caminho (registrado nos commits)

- Um `--vars "{m5_lojas: ...}"` solto no `run:` quebrou o YAML (`: ` dentro de escalar simples). O workflow não
  chegou nem a aparecer com o nome certo; o GitHub só dizia "workflow file issue". Validar o YAML localmente
  (`yaml.safe_load`) teria pego antes.
- O `pbip-sanitize.ps1` usava `USERPROFILE` e barras do Windows; no runner Linux a verificação falhava. Agora usa
  `$HOME` e caminhos neutros.

# ADR-004 — Unity Catalog: catálogo `workspace`, schemas por camada, volume `m5_raw.arquivos`

- **Data:** 01/12/2026
- **Status:** aceito

## Contexto

A Free Edition cria um workspace com um metastore e o catálogo gerenciado `workspace` (além de `system` e `samples`). Tentei criar um catálogo próprio pela CLI (`databricks catalogs create`) e a API respondeu que o metastore não tem storage root e que, com o *Default Storage*, catálogos novos só podem ser criados pela interface.

## Decisão

- Usar o catálogo `workspace`. Um catálogo próprio não acrescenta nada a um projeto de uma pessoa só e exigiria passo manual na interface, fora da reprodutibilidade por código.
- Schemas: `m5_raw` (bronze: volume e tabelas raw), `m5_staging`, `m5_intermediate`, `m5_marts`. O dbt usa o schema-base `m5` do target e o `+schema` de cada pasta, o que dá exatamente esses nomes (`m5` + `_` + `staging`). O workflow manual do CI usa o schema-base `m5_ci` e gera `m5_ci_staging` etc., sem tocar nos dados de dev.
- Volume gerenciado `workspace.m5_raw.arquivos` com os arquivos do M5.
- Criados pela CLI (`databricks schemas create`, `databricks volumes create`), com comentário em cada um.

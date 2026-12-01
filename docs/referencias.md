# Referências consultadas

Documentação oficial (e o que não era oficial, marcado) conferida durante a execução, com a data da consulta. Onde a
documentação não respondia, testei e registrei o resultado no ADR correspondente.

## Databricks Free Edition e plataforma (01/12/2026)

- [Free Edition limitations (AWS)](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations): só serverless, um SQL warehouse 2X-Small, uso justo, saída de internet restrita, uso não comercial, verificação pelo LinkedIn aumenta alguns limites.
- [Free Edition limitations (Azure Learn)](https://learn.microsoft.com/en-us/azure/databricks/getting-started/free-edition-limitations): mesma página espelhada.
- [Página de cadastro da Free Edition](https://www.databricks.com/learn/free-edition).
- Fórum (não oficial): [Resource exhausted no serverless da Free Edition](https://community.databricks.com/t5/get-started-discussions/resource-exhausted-i-cannot-work-with-a-serverless-in-my-free/td-p/154770) — relato de que, ao passar da cota, o compute para pelo resto do dia e dados/configurações ficam.
- [read_files table-valued function](https://docs.databricks.com/sql/language-manual/functions/read_files.html) e [File metadata column (`_metadata`)](https://docs.databricks.com/ingestion/file-metadata-column.html).
- [Work with files in Unity Catalog volumes](https://docs.databricks.com/aws/en/volumes/volume-files) e [upload pela interface](https://docs.databricks.com/aws/en/ingestion/file-upload).
- [Databricks CLI — auth commands](https://docs.databricks.com/dev-tools/cli/auth-commands.html) (OAuth U2M com `databricks auth login`).

## dbt (01/12/2026)

- PyPI (consulta com `pip index versions` e o metadado do wheel): `dbt-core` 1.12.7, `dbt-databricks` 1.13.1 (exige `dbt-core>=1.11.2,<1.12.8`), `sqlfluff` 4.5.0, `kaggle` 2.2.5, `databricks-sql-connector` 4.10.0 (fora do intervalo do adaptador; usei 4.9.0).
- [dbt Core v1.12 is GA](https://www.getdbt.com/blog/dbt-core-v1-12-is-ga) e [Upgrading to v1.12](https://docs.getdbt.com/docs/dbt-versions/core-upgrade/upgrading-to-v1.12.md).
- [Fusion availability](https://docs.getdbt.com/docs/fusion/fusion-availability.md) e [dbt release notes](https://docs.getdbt.com/docs/dbt-versions/release-notes): dbt Core v2.0 em alfa; adaptador Databricks do Fusion em preview para uso local.
- [Connect Databricks to dbt (setup)](https://docs.getdbt.com/reference/warehouse-setups/databricks-setup) e [Configure sign-on from dbt Core (OAuth)](https://learn.microsoft.com/en-us/azure/databricks/integrations/configure-oauth-dbt): `auth_type: oauth`.
- [dbt-databricks releases](https://github.com/databricks/dbt-databricks/releases).
- [dbt Hub — dbt_utils](https://hub.getdbt.com/dbt-labs/dbt_utils/latest/): 1.4.1 (API do Hub).
- Código-fonte do `sqlfluff` 4.5 instalado (`core/templaters/jinja.py`, `builtins/dbt.py`): como o templater jinja emula `var()` e carrega `library_path`, base do stub em `tools/sqlfluff_libs/`.

## Kaggle e M5 (01/12/2026)

- [Kaggle CLI (docs/README)](https://github.com/Kaggle/kaggle-cli): token novo pela variável `KAGGLE_API_TOKEN` ou `~/.kaggle/access_token`; o `kaggle.json` virou "Legacy API Credentials".
- [kagglehub README](https://raw.githubusercontent.com/Kaggle/kagglehub/main/README.md): onde gerar o token (Settings → API → Generate New Token).
- [Competição M5 Forecasting – Accuracy](https://www.kaggle.com/competitions/m5-forecasting-accuracy) e [regras](https://www.kaggle.com/competitions/m5-forecasting-accuracy/rules).
- [M5 Competition — University of Nicosia (MOFC)](https://www.unic.ac.cy/iff/research/forecasting/m5-competition/): dados cedidos pelo Walmart, competição de 02/03 a 30/06/2020.
- Syntetos, A. A.; Boylan, J. E.; Croston, J. D. (2005). *On the categorization of demand patterns*. Journal of the Operational Research Society, 56(5), 495–503 (cortes 1,32 e 0,49).

## Power BI (01/12/2026)

- [Conector Databricks (Power Query)](https://learn.microsoft.com/en-us/power-query/connectors/databricks) e [Azure Databricks](https://learn.microsoft.com/en-us/power-query/connectors/databricks-azure): ADBC padrão em conexões novas desde fev/2026; PAT do conector Azure Databricks serve para AWS/GCP; Community Edition não suportada.
- [Connect Power BI Desktop to Databricks (AWS)](https://docs.databricks.com/aws/en/partners/bi/power-bi-desktop).
- [PBIR will become the default report format](https://powerbi.microsoft.com/en-us/blog/pbir-will-become-the-default-power-bi-report-format-get-ready-for-the-transition/): PBIR padrão no Desktop desde a versão de março de 2026.

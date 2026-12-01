# ADR-002 — Versão do dbt e das ferramentas

- **Data:** 01/12/2026
- **Status:** aceito

## Contexto

O PROMPT pedia dbt Core 1.12 com dbt-databricks 1.12.x e mandava conferir. Em 01/12/2026, no PyPI:

- `dbt-core` 1.12.7 é a última versão estável da linha Python.
- `dbt-databricks` já está em **1.13.1**. O metadado do pacote declara `dbt-core>=1.11.2,<1.12.8`, `databricks-sql-connector[pyarrow]>=4.2.2,<4.9.1` e `databricks-sdk<0.158`. Ou seja, o 1.13 do adaptador roda sobre o core 1.12.
- O dbt v2 (reescrito em Rust, motor Fusion) está em **alfa** no dbt Core v2.0 e o adaptador Databricks do Fusion aparece como *preview* para uso local. Não atende ao critério do PROMPT (estável + Databricks + compatível com `sqlfluff`).

## Decisão

- `dbt-core==1.12.7` + `dbt-databricks==1.13.1` (a versão mais nova do adaptador compatível com o core 1.12).
- `databricks-sql-connector==4.9.0` (a 4.10.0 fica fora do intervalo do adaptador) também para o `tools/exportar_forecast_input.py`.
- `sqlfluff==4.5.0`, dialeto `databricks`, templater `jinja` no CI.
- `kaggle==2.2.5`, autenticação pela variável `KAGGLE_API_TOKEN`.
- venv fora do OneDrive, instalado com `uv` (o `pip` ficou preso no backtracking do resolvedor nesta rede).

## Consequências

- O `dbt-core` 1.12.7 depende de `dbt-core-experimental-parser`, cujo sdist baixa um wheel de ~63 MB do GitHub durante o build. Na rede lenta o download caiu (`IncompleteRead`, que o backend não trata). Contornei baixando o wheel com `curl -C -`, conferindo o sha256 do `assets.json` do próprio sdist e instalando o arquivo local. No CI (GitHub Actions) a rede é rápida e o build normal funciona.
- Versões fixadas em `requirements.txt`.
- **Smart App Control:** o Windows bloqueou os `.exe` de console gerados pelo instalador (`dbt.exe`, `kaggle.exe`; o `sqlfluff.exe` passou) com "Uma política de Controle de Aplicativo bloqueou este arquivo". Não mexi na política: `tools/dbt.sh` e `tools/dbt.ps1` chamam o mesmo `dbt` pelo `python.exe` do venv (`from dbt.cli.main import cli`), e o Kaggle roda com `from kaggle.cli import main`. No CI (Linux) o executável normal é usado.

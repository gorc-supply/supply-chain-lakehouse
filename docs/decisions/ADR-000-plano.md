# ADR-000 — Plano do Supply Chain Lakehouse

- **Data:** 01/12/2026
- **Status:** aceito

## Diagnóstico (fase 0)

| Item | Situação |
|---|---|
| Ferramentas no PC | Git 2.56, GitHub CLI 2.105 (logado como `gorc-supply`), Python 3.12, `uv` 0.13.9, Databricks CLI 1.28, Node, Tesseract. Power BI Desktop instalado pela Microsoft Store. Sem `kaggle` (vai no venv) e sem `ffmpeg` standalone (o Playwright traz um, só para gravação dele). |
| Rede | download medido em ~45 KB/s. O `pip` travou no resolvedor e o `uv` levou 35 min só baixando; tudo que é pesado precisa de retomada (`curl -C -`) e de planejamento. |
| Desafios 3 e 4 | reaproveito `check-secrets` (com os padrões novos), `tools/screenshots/` (`navegador_cdp.py`, `cdpcap.py`, `verify.py`), formato de ADR e de `PENDENCIAS.md`, README com resumo em inglês no topo. |
| Versões (PyPI, 01/12/2026) | `dbt-core` 1.12.7, `dbt-databricks` 1.13.1 (aceita `dbt-core` >=1.11.2,<1.12.8), `sqlfluff` 4.5.0, `kaggle` 2.2.5, `databricks-sql-connector` 4.9.0 (o 4.10 fica fora do intervalo do adaptador). Ver [ADR-002](ADR-002-versao-dbt.md). |
| Free Edition | conferido na documentação: só serverless, um SQL warehouse 2X-Small, uso justo com cota, saída de internet restrita, uso não comercial. Detalhes e links em [docs/referencias.md](../referencias.md). |
| Power BI | conector "Azure Databricks" (PAT, serve para AWS) e "Databricks" (OAuth, AWS); ADBC padrão nas conexões novas desde fev/2026; Free/Community Edition não aparece como suportada. Testo os dois. |

## Mudança na fase 2: cadastro e login (01/12/2026)

O cadastro da Free Edition travou no Chromium do Playwright. O Gabriel fechou o Chromium e criou a conta **no navegador padrão dele, com login do Google (Gmail pessoal)**, não com a conta Microsoft que o PROMPT recomendava. Consequências:

- **Autenticação da Databricks CLI e do dbt:** OAuth U2M que abre no **navegador padrão** (onde a sessão já existe), e ele confirma lá. `tools/login-databricks.ps1` pede o endereço do workspace numa janela local (nunca pelo chat), roda `databricks auth login` com o perfil `supply-chain-lakehouse` e grava só no `~/.databrickscfg` (fora do repo).
- **Prints:** o Chromium do Playwright continua sendo o navegador das capturas, com o perfil do projeto em `%LOCALAPPDATA%\supply-chain-lakehouse-playwright\`. Quando precisar, eu abro e ele faz o login com o Google lá.
- **Máscara dos prints e `check-secrets`:** o e-mail da conta passa a ser um Gmail; ele entra em `tools/sensiveis.local.txt` (ignorado pelo git) e na máscara do `cdpcap.py`, sem aparecer em nenhum arquivo versionado.

## Sequência (fases do PROMPT)

0 diagnóstico → 1 repo → 2 conta e workspace → 3 carga do M5 → 4 staging e piloto `CA_1` → 5 intermediate, marts e incremental → 6 testes e docs → 7 Power BI → 8 CI e Pages → 9 estudo → 10 README e portfólio → 11 relatório.

## Nomes

| Item | Nome |
|---|---|
| Repositório | `gorc-supply/supply-chain-lakehouse` (público) |
| Catálogo | o padrão do workspace (confirmado na fase 2) |
| Schemas | `m5_raw`, `m5_staging`, `m5_intermediate`, `m5_marts` (+ `m5_ci` para o workflow manual) |
| Volume | `m5_raw.arquivos` |
| venv | `%USERPROFILE%\.venvs\supply-chain-lakehouse\` |
| Dados locais | `%USERPROFILE%\dados\m5\` |
| Perfil do navegador | `%LOCALAPPDATA%\supply-chain-lakehouse-playwright\` |

## Riscos e plano B

| Risco | Plano B |
|---|---|
| Internet lenta para subir ~430 MB de CSV | subir o `.zip` do Kaggle (bem menor) ao volume e descompactar dentro do Databricks; os CSVs pequenos também pela interface, para o print |
| Cota da Free Edition | piloto `CA_1` medido antes; um workload por vez; se estourar, avançar em docs/estudo/CI e retomar no dia seguinte |
| PAT bloqueado na Free Edition | OAuth U2M local; CI só com `parse` + `sqlfluff` ([ADR-006](ADR-006-ci-sem-credencial.md) se for o caso) |
| Conector do Power BI recusar a Free Edition | testar "Azure Databricks" (PAT) e "Databricks" (OAuth); se nenhum, Import a partir de Parquet exportado pelo conector Python e registrar |

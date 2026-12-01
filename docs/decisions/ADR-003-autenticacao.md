# ADR-003 — Autenticação: OAuth U2M local, PAT só onde for inevitável

- **Data:** 01/12/2026
- **Status:** aceito

## Decisão

- **Databricks CLI (local):** `databricks auth login` (OAuth U2M) com o perfil `supply-chain-lakehouse`, pelo navegador padrão, onde o Gabriel já tem a sessão do Google. O endereço do workspace é pedido por `tools/login-databricks.ps1` numa janela local e fica só no `~/.databrickscfg`; o token OAuth fica no armazenamento seguro da CLI (`auth_storage = secure`).
- **dbt (local):** target `dev` do `profiles.yml` com `auth_type: oauth`. Funcionou na Free Edition com o `dbt-databricks` 1.13.1 (`dbt debug`: "All checks passed", 01/12/2026). Host e HTTP path não ficam em arquivo: `tools/ambiente.py` lê o host do perfil da CLI e descobre o único warehouse pela API, só em memória, antes de chamar o dbt (`tools/dbt.sh` / `tools/dbt.ps1`).
- **PAT:** só para o GitHub Actions (workflow manual) e, se o OAuth não servir, para o Power BI. Validade curta e comentário `supply-chain-lakehouse`. Gerado pela CLI e entregue direto ao `gh secret set` pela entrada padrão, sem passar por tela, chat, arquivo ou log.

## Por quê

OAuth U2M não deixa segredo de longa duração no disco e é o que a Databricks recomenda no lugar de PAT. Na Free Edition não há console de conta nem service principal com OAuth M2M para o CI, então o PAT continua sendo o único caminho para o GitHub Actions.

# CLAUDE.md — Supply Chain Lakehouse

Convenções deste repositório para sessões futuras do Claude Code. Fale com o Gabriel em português; commits em inglês.

## O projeto

M5 (Kaggle) → volume do Unity Catalog → tabelas raw Delta → dbt (staging → intermediate → marts) → Power BI (PBIP, Import) e, depois, o Forecast Lab. Plataforma: **Databricks Free Edition** (custo zero; serverless; um SQL warehouse 2X-Small; cota diária de uso justo). Nada de recurso no Azure nem serviço pago.

## Ambiente local

- venv fora do OneDrive: `%USERPROFILE%\.venvs\supply-chain-lakehouse\` (versões fixas em `requirements.txt`; instale com `uv pip install -r requirements.txt`).
- Dados do M5: `%USERPROFILE%\dados\m5\` (nunca no repo).
- `profiles.yml` real em `%USERPROFILE%\.dbt\`, lendo tudo por `env_var()`; no repo só `dbt/profiles.example.yml` e o profile fictício `dbt/ci/profiles.yml`.
- Navegador de automação: Chromium do Playwright com perfil em `%LOCALAPPDATA%\supply-chain-lakehouse-playwright\`. Nunca o Edge. Login sempre digitado pelo Gabriel.
- A pasta tem espaços no nome: caminhos sempre entre aspas.

## Regras

- **Segredos:** token nunca no chat, em arquivo versionado ou em log. Quando precisar de um, peça que o Gabriel cole num prompt oculto (`Read-Host -AsSecureString`) e use só a variável de ambiente do processo. Nada de host, HTTP path, ID de warehouse/workspace/conta ou e-mail no repo, nos prints, no PBIP ou no site do dbt docs.
- Antes de todo push: `bash tools/check-secrets.sh` e, se o Power BI mudou, `powershell -File tools/pbip-sanitize.ps1 -Modo sanitizar`.
- **Honestidade:** todo número em README, `docs/` ou posts sai de uma consulta salva em `docs/resultados/` (SQL + CSV). O M5 não tem estoque: indicador que dependa de estoque só com prefixo `sim_` e premissas explícitas.
- Cota da Free Edition: um workload por vez (não deixe notebook serverless e warehouse trabalhando juntos). Se a cota estourar, anote e avance no que não usa compute.
- Decisões novas viram ADR curto em `docs/decisions/`.

## SQL e dbt

- Padrão de estilo em `docs/padrao-sql.md`; `sqlfluff lint dbt/models` precisa passar (dialeto `databricks`, templater `jinja` no CI).
- Camadas: `stg_` (limpa, tipa, um modelo por fonte), `int_` (regras reutilizáveis), `dim_`/`fct_`/`mart_` (consumo).
- Toda coluna nova precisa de descrição no `.yml`; toda métrica nova, de entrada em `docs/metricas.md` e docs block.
- Recorte de dados só pela var `m5_estados` (e `m5_lojas` para o piloto).

## Modo tutor (pasta `estudo/`)

Quando o Gabriel pedir ajuda num exercício de `estudo/`:

1. **Não mostre a solução** nem abra/cite `estudo/solucoes/` a menos que ele peça explicitamente ("mostra a solução", "desisto").
2. Dê dicas em níveis, um por vez, esperando ele tentar entre um e outro:
   - **Nível 1 — conceito:** qual ideia de SQL resolve (ex.: "isso é um problema de gaps and islands").
   - **Nível 2 — estrutura:** o esqueleto das CTEs, com nomes e o que cada uma devolve, sem o código.
   - **Nível 3 — trecho:** só o pedaço difícil (ex.: a cláusula `OVER (...)`), não a consulta inteira.
3. Se ele mandar a consulta dele, rode (se houver conexão), compare o resultado com o formato esperado e aponte **onde** está o erro com uma pergunta antes de corrigir.
4. Ao terminar um exercício, sugira marcar em `estudo/progresso.md`.

# Pendências e estado final (01/12/2026)

## Status por fase

| Fase | Status | Observação |
|---|---|---|
| 0 · Diagnóstico e plano | ✅ | [ADR-000](docs/decisions/ADR-000-plano.md), [referências](docs/referencias.md) |
| 1 · Fundação do repo | ✅ | venv fora do OneDrive (`uv`), `requirements.txt` fixado, `CLAUDE.md` com modo tutor, `check-secrets`, noreply local, repo público |
| 2 · Conta e workspace | ✅ | Free Edition criada por você (Google); CLI e dbt com OAuth U2M; schemas e volume pela CLI ([ADR-003](docs/decisions/ADR-003-autenticacao.md), [ADR-004](docs/decisions/ADR-004-unity-catalog.md)) |
| 3 · Carga do M5 | ✅ | download, hashes, 3 arquivos pela CLI + `calendar.csv` pela interface, 4 tabelas raw por `run-operation` |
| 4 · dbt staging | ✅ | UNPIVOT por macro, piloto `CA_1`, CA e 3 estados medidos ([ADR-001](docs/decisions/ADR-001-recorte-de-dados.md)) |
| 5 · Intermediate e marts | ✅ | estrela, fato incremental (validation → evaluation: +853.720 linhas), 10 marts + 1 simulado |
| 6 · Testes e docs | ✅ | 93 genéricos + 5 singulares + 1 unit test, docs de todas as colunas, `metricas.md`, `sql-explicado/`, Query Profile, exposures, site no Pages |
| 7 · Power BI | ✅ | PBIP por código, 23 medidas, 3 páginas, OAuth com o conector Databricks, PDF, prints e vídeo automatizados ([ADR-005](docs/decisions/ADR-005-power-bi.md)) |
| 8 · CI | ⚠️ | CI verde e Pages publicado; o workflow manual depende dos secrets (ver pendência 1) |
| 9 · Estudo | ✅ | 30 exercícios, 30 soluções executadas com status ok |
| 10 · README e portfólio | ✅ | README, posts e cards, 13 prints verificados por OCR |
| 11 · Relatório | ✅ | este arquivo |

## Último `dbt build`

`bash tools/dbt.sh build` com `m5_estados = [CA, TX, WI]` e `m5_fonte_vendas = evaluation` (incremental):
**121 OK, 0 erros, 0 avisos, 2 no-op (as exposures), 2 min 49 s** ([log](docs/resultados/dbt-build-final.txt)).
22 modelos, 93 testes genéricos, 5 testes singulares de regra de negócio e 1 unit test. Recorte: os 3 estados (10 lojas,
30.490 séries, 59.181.090 linhas no fato).

## Links

- Repositório: https://github.com/gorc-supply/supply-chain-lakehouse
- dbt docs (GitHub Pages): https://gorc-supply.github.io/supply-chain-lakehouse/
- PDF do Power BI: https://github.com/gorc-supply/supply-chain-lakehouse/blob/main/powerbi/export/supply-chain-lakehouse.pdf
- Vídeo: https://github.com/gorc-supply/supply-chain-lakehouse/blob/main/powerbi/export/supply-chain-lakehouse.webm

## Segredos

- `check-secrets` limpo antes de cada push (e no CI), com os padrões do projeto (`dapi…`, `*.cloud.databricks.com`,
  HTTP path de warehouse, `KGAT_…`, `kaggle.json`, e-mails, GUIDs) e os termos reais de `tools/sensiveis.local.txt`
  (host, IDs, e-mail), que nunca é versionado.
- 13 prints com máscara no DOM e OCR depois ([images/VERIFICACAO.md](images/VERIFICACAO.md)); os do Power BI saem do PDF,
  sem a barra de título do Desktop (que mostra o nome da conta).
- PBIP sanitizado: host e HTTP path são placeholders (`tools/pbip-sanitize.ps1 -Modo verificar` passa no CI).
- Site do dbt docs sanitizado: o `catalog.json` trazia o ID da conta nas propriedades das tabelas; o
  `tools/sanitizar_dbt_docs.py` corta e confere antes de publicar.
- Todos os commits com `348834311+gorc-supply@users.noreply.github.com` (conferido pelo `check-secrets` em todo o histórico).
- Nenhum token gravado em disco: CLI, dbt e Power BI usam OAuth. O token do Kaggle só existiu na memória da janela de download.

## Decisões que tomei sozinho

- [ADR-000 · Plano (e a mudança do login para o Google no navegador normal)](docs/decisions/ADR-000-plano.md)
- [ADR-001 · Recorte: os 3 estados, com tempos medidos](docs/decisions/ADR-001-recorte-de-dados.md)
- [ADR-002 · dbt-core 1.12.7 + dbt-databricks 1.13.1, uv, Smart App Control](docs/decisions/ADR-002-versao-dbt.md)
- [ADR-003 · OAuth U2M local; PAT só para o CI](docs/decisions/ADR-003-autenticacao.md)
- [ADR-004 · Catálogo `workspace`, schemas por camada](docs/decisions/ADR-004-unity-catalog.md)
- [ADR-005 · Power BI: PBIP por código, conector Databricks com OAuth, PDF e vídeo automatizados](docs/decisions/ADR-005-power-bi.md)
- [ADR-006 · CI sem credencial; build de verdade só no workflow manual](docs/decisions/ADR-006-ci-sem-credencial.md)
- [ADR-007 · Uso dos dados do M5 conforme as regras](docs/decisions/ADR-007-uso-dos-dados-m5.md)

## Pendências que dependem de você

1. **Secrets do CI e uma execução do workflow manual** (≈ 5 min). Gerar o token (Settings → Developer → Access tokens,
   nome `supply-chain-lakehouse-ci`, 7 dias, escopo BI Tools com `sql` em "Read + Restricted query + Write"), rodar
   `powershell -ExecutionPolicy Bypass -File tools/cadastrar-secrets-ci.ps1` e colar o token. Depois:
   `gh workflow run dbt-build-manual.yml -R gorc-supply/supply-chain-lakehouse` (gasta um pouco da cota do dia).
2. **Amostras de dados no repositório** (decisão, ≈ 2 min). As regras do M5 proíbem redistribuir os dados
   ([ADR-007](docs/decisions/ADR-007-uso-dos-dados-m5.md)). Não há nenhum arquivo do M5 no repo, mas o print
   `images/02-tabelas-raw.png` mostra 14 linhas da tabela raw e `docs/sql-explicado/` tem amostras de poucas linhas.
   Eu considero ilustração; se você preferir o lado conservador, me peça para trocar o print 02 por um da lista de
   tabelas sem a aba de amostra e resumir as amostras.
3. **Verificação pelo LinkedIn na Free Edition** (opcional, ≈ 3 min). Não foi preciso: nenhuma execução bateu na cota.
   Vale fazer se você for usar mais o workspace (o botão "Verify identity" fica no topo).
4. **Publicar o portfólio** (≈ 15 min): revisar o README no GitHub, postar [o post em português](docs/portfolio/post-linkedin-pt.md)
   (ou [em inglês](docs/portfolio/post-linkedin-en.md)) com o print 12 ou o vídeo, e atualizar o card no seu site com
   [card-site-pt.md](docs/portfolio/card-site-pt.md) / [card-site-en.md](docs/portfolio/card-site-en.md) (outro prompt).
5. **Conta inativa** (lembrete): a Free Edition pode apagar contas sem uso por muito tempo. Se acontecer, o README tem o
   passo a passo para recarregar (≈ 40 min, a maior parte no download do Kaggle).
6. **Estudo** (contínuo): começar por [estudo/README.md](estudo/README.md) e marcar em [estudo/progresso.md](estudo/progresso.md).
   Para ajuda, peça ao Claude no modo tutor (dicas em níveis, sem a solução).

Limpeza local opcional: o perfil do Chrome do projeto fica em `%LOCALAPPDATA%\supply-chain-lakehouse-playwright\chrome`
(com a sessão do Databricks); apague quando não for mais tirar prints.

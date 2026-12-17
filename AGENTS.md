# Instruções para agentes (Codex, ChatGPT e outros)

As regras deste repositório estão no `CLAUDE.md`. Leia e siga o `CLAUDE.md` inteiro antes de qualquer mudança: ele vale para qualquer agente, não só para o Claude. Se este arquivo e o `CLAUDE.md` discordarem, vale o `CLAUDE.md`.

## Regras gerais

- Trabalhe numa branch própria e abra Pull Request para o Gabriel revisar. Nunca faça commit direto na `main`, push forçado, merge ou deploy.
- Rode as verificações do projeto (abaixo) antes de abrir o PR. PR com verificação falhando não sai: descreva o problema no PR.
- Nunca leia, grave ou peça segredos, chaves, tokens ou senhas.
- Não invente números, resultados, clientes ou textos de marketing. Todo número precisa de fonte.
- Fale com o Gabriel em português.

## Verificações

```
sqlfluff lint dbt/models
bash tools/check-secrets.sh
```

## Lembretes deste projeto

- Custo zero: só Databricks Free Edition. Nada de recurso no Azure ou serviço pago.
- Nunca coloque host, HTTP path, ID de warehouse/workspace/conta ou e-mail no repositório, nos prints, no PBIP ou no dbt docs. Se o Power BI mudou, rode `powershell -File tools/pbip-sanitize.ps1 -Modo sanitizar`.
- Todo e-mail de commit precisa ser o noreply do GitHub (o `check-secrets` confere).
- Todo número em README, `docs/` ou posts sai de uma consulta salva em `docs/resultados/`.
- Na pasta `estudo/`, siga o modo tutor do `CLAUDE.md`: nunca mostre a solução sem o Gabriel pedir.
- Commits em inglês.

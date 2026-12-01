#!/usr/bin/env bash
# Checagem antes de cada push. Herdado da série DIO Azure Databricks (Desafios 2 a 4) e adaptado ao
# Supply Chain Lakehouse (Databricks Free Edition na AWS, Kaggle, Power BI).
#
# Procura, no conteúdo STAGED e em todos os arquivos rastreados:
#   - tokens: PAT do Databricks (dapi...), token da API do Kaggle (KGAT_...), GitHub, JWT
#   - host de workspace (*.cloud.databricks.com e adb-*.azuredatabricks.net) e HTTP path de warehouse com ID
#   - e-mails (exceto o noreply do GitHub e o genérico da atribuição de commit)
#   - GUIDs (IDs de conta/workspace)
#   - termos literais em tools/sensiveis.local.txt (ignorado pelo git): host real, ID do warehouse,
#     ID do workspace, e-mail da conta. Um termo por linha. Nunca são impressos.
# Também confere: arquivos proibidos rastreados (dados, kaggle.json, profiles.yml real, cache do Power BI)
# e o e-mail de autor/committer de todos os commits (só noreply).
#
# Uso: bash tools/check-secrets.sh
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

GUID='[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}'
EMAIL='[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'
HOST='([A-Za-z0-9-]+\.cloud\.databricks\.com|adb-[0-9]{6,}\.[0-9]+\.azuredatabricks\.net|[A-Za-z0-9-]+\.gcp\.databricks\.com)'
HTTPPATH='/sql/1\.0/(warehouses|endpoints)/[0-9a-fA-F]{8,}'
TOKEN='(dapi[0-9a-f]{32}|dose[0-9a-f]{32}|KGAT_[A-Za-z0-9]{8,}|gh[pousr]_[A-Za-z0-9]{20,}|eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,})'
# Exceções legítimas: placeholders e e-mails genéricos.
ALLOW='(00000000-0000-0000-0000-000000000000|xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx|noreply@anthropic\.com|usuario@\*\*\*\*|users\.noreply\.github\.com|dbc-xxxxxxxx-xxxx\.cloud\.databricks\.com|seu-workspace\.cloud\.databricks\.com|/sql/1\.0/warehouses/0000000000000000|git@github\.com)'

found=0
check() {
  local label="$1" pattern="$2" source="$3" hits
  hits=$(printf '%s' "$source" | grep -nEo "$pattern" | grep -vE "$ALLOW" || true)
  if [[ -n "$hits" ]]; then
    echo "ALERTA [$label]:"; echo "$hits" | sed -E 's/^([0-9]+:.{0,4}).*/\1…(ocultado)/' | head -20
    found=1
  fi
}

SELF=":!tools/check-secrets.sh"
# O "+" do diff é removido para não virar falso positivo.
staged=$(git diff --cached -U0 -- . "$SELF" | grep -E '^\+' | grep -vE '^\+\+\+' | sed 's/^+//' || true)
# grep -I ignora binários (PNG/PDF); prints são conferidos por OCR (tools/screenshots/verify.py).
tracked=$( { git ls-files -z -- . "$SELF"; git diff --cached --name-only -z --diff-filter=A -- . "$SELF"; } \
  | sort -zu | xargs -0 -r grep -Ih "" 2>/dev/null || true)

for src_name in staged tracked; do
  src="${!src_name}"
  check "$src_name/token" "$TOKEN" "$src"
  check "$src_name/host do workspace" "$HOST" "$src"
  check "$src_name/http path" "$HTTPPATH" "$src"
  check "$src_name/e-mail" "$EMAIL" "$src"
  # GUIDs que o Power BI grava sozinho (lineageTag, logicalId, id de visual) são aleatórios, não identificam conta
  check "$src_name/GUID" "$GUID" "$(printf '%s' "$src" | grep -vE 'lineageTag|logicalId|sourceLineageTag|"(id|name)": *"[0-9a-f-]{36}"' || true)"
done

# Termos literais sensíveis (host real, IDs, e-mail), só em memória.
LOCAL_TERMS="tools/sensiveis.local.txt"
if [[ -f "$LOCAL_TERMS" ]]; then
  while IFS= read -r termo || [[ -n "$termo" ]]; do
    termo="${termo%%$'\r'}"
    [[ -z "$termo" || "$termo" == \#* ]] && continue
    if printf '%s\n%s' "$staged" "$tracked" | grep -qiF -- "$termo"; then
      echo "ALERTA [termo sensível de $LOCAL_TERMS, linha começando com '${termo:0:3}…']"; found=1
    fi
    # PDFs e PNGs: termo em texto puro dentro de binário (o OCR cobre o resto)
    bin_hits=$(git ls-files -z -- '*.pdf' '*.pbix' '*.png' | xargs -0 -r grep -liaF -- "$termo" 2>/dev/null || true)
    if [[ -n "$bin_hits" ]]; then
      echo "ALERTA [termo sensível dentro de PDF/PBIX rastreado]"; found=1
    fi
  done < "$LOCAL_TERMS"
else
  echo "aviso: $LOCAL_TERMS não existe; só os padrões genéricos foram checados."
fi

# Arquivos que nunca podem ser rastreados
if { git ls-files; git diff --cached --name-only; } | sort -u | grep -iE \
  '((^|/)PROMPT[^/]*\.md$|superprompt|kaggle\.json|(^|/)access_token$|\.local\.(json|yml|txt)$|(^|/)\.env$|(^|/)profiles\.yml$|\.csv$|\.zip$|\.parquet$|localSettings\.json|cache\.abf|(^|/)target/|dbt_packages/)' \
  | grep -vE '^(docs/resultados/.*\.csv|dbt/ci/profiles\.yml|dbt/seeds/.*\.csv|dbt/tests/fixtures/.*\.csv)$'; then
  echo "ALERTA: arquivo proibido rastreado (ver acima)"; found=1
fi

# PBIP: host/HTTP path reais nos parâmetros do Power Query (tools/pbip-sanitize.ps1 -Modo verificar)
if [[ -d powerbi ]]; then
  PS=$(command -v pwsh || command -v powershell.exe || true)
  if [[ -n "$PS" ]]; then
    "$PS" -NoProfile -ExecutionPolicy Bypass -File tools/pbip-sanitize.ps1 -Modo verificar >/dev/null 2>&1       || { echo "ALERTA: PBIP com valor real (rode tools/pbip-sanitize.ps1 -Modo sanitizar)"; found=1; }
  fi
fi

# E-mail dos commits: só o noreply do GitHub
if git rev-parse -q --verify HEAD >/dev/null; then
  ruins=$(git log --all --format='%ae%n%ce' | sort -u | grep -vE 'users\.noreply\.github\.com$|^noreply@github\.com$' || true)
  if [[ -n "$ruins" ]]; then
    echo "ALERTA: commit com e-mail fora do noreply (${ruins:0:2}…)"; found=1
  fi
fi

if [[ $found -eq 0 ]]; then
  echo "check-secrets: nenhum token, host, HTTP path, e-mail, GUID ou arquivo proibido encontrado. OK para push."
else
  echo "check-secrets: REPROVADO. Corrija antes do push."; exit 1
fi

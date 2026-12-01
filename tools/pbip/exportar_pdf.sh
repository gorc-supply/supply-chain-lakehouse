#!/usr/bin/env bash
# Ciclo completo do relatório: gera o PBIP, abre no Power BI Desktop, atualiza (credencial já salva no Desktop),
# exporta o PDF (Arquivo > Exportar > Exportar em PDF, por cliques na janela) e gera os prints das páginas a partir
# do PDF. Coordenadas medidas na janela maximizada de 1720x940 do meu PC; em outra tela, ajuste ou faça à mão.
# Uso: PBI_CONECTOR=Databricks bash tools/pbip/exportar_pdf.sh
set -uo pipefail
cd "$(dirname "$0")/../.."
PY="$USERPROFILE/.venvs/supply-chain-lakehouse/Scripts/python.exe"
J=SupplyChainLakehouse
bash tools/pbip/abrir_pbi.sh "$TEMP/pbi-aberto.png" >/dev/null
"$PY" tools/screenshots/clicar_janela.py $J 708 130 >/dev/null   # Atualizar
sleep 75
"$PY" tools/screenshots/clicar_janela.py $J 296 880 >/dev/null   # página 1
sleep 3
touch "$TEMP/_marca_pdf"
"$PY" tools/screenshots/clicar_janela.py $J 68 62 >/dev/null     # Arquivo
sleep 4
"$PY" tools/screenshots/clicar_janela.py $J 117 513 >/dev/null   # Exportar
sleep 3
"$PY" tools/screenshots/clicar_janela.py $J 438 284 >/dev/null   # Exportar em PDF
for i in $(seq 1 60); do
  f=$(find "$TEMP/Power BI Desktop" -name "$J.pdf" -newer "$TEMP/_marca_pdf" 2>/dev/null | head -1)
  [ -n "$f" ] && break; sleep 3
done
[ -z "$f" ] && { echo "PDF não apareceu"; exit 1; }
sleep 3
mkdir -p powerbi/export && cp "$f" powerbi/export/supply-chain-lakehouse.pdf
PYTHONIOENCODING=utf-8 "$PY" -W ignore - <<'PYEOF'
import fitz
doc = fitz.open("powerbi/export/supply-chain-lakehouse.pdf")
for i, nome in enumerate(["11-pbi-visao-executiva", "12-pbi-abc-xyz-intermitencia", "13-pbi-eventos-preco"]):
    doc[i].get_pixmap(dpi=150).save(f"images/{nome}.png")
print(f"PDF com {doc.page_count} páginas exportado e 3 prints gerados")
PYEOF

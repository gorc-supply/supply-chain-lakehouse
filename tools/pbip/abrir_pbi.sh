#!/usr/bin/env bash
# Fecha o Power BI Desktop, regenera o PBIP, aplica os valores reais (só local) e reabre pelo próprio arquivo;
# espera o título mudar e tira uma captura de trabalho (fora do repo). Uso: bash tools/pbip/abrir_pbi.sh [captura.png] [--sem-gerar]
set -uo pipefail
cd "$(dirname "$0")/../.."
PY="$USERPROFILE/.venvs/supply-chain-lakehouse/Scripts/python.exe"
CAP="${1:-$TEMP/pbi.png}"
powershell.exe -NoProfile -Command "Get-Process PBIDesktop,msmdsrv -ErrorAction SilentlyContinue | Stop-Process -Force; while (Get-Process PBIDesktop -ErrorAction SilentlyContinue) { Start-Sleep 1 }" >/dev/null
if [[ "${2:-}" != "--sem-gerar" ]]; then
  PYTHONIOENCODING=utf-8 "$PY" tools/pbip/gerar_pbip.py || exit 1
fi
for t in 1 2 3; do powershell.exe -NoProfile -ExecutionPolicy Bypass -File tools/pbip-sanitize.ps1 -Modo restaurar >/dev/null && break; sleep 3; done
sleep 3
powershell.exe -NoProfile -Command "Start-Process -FilePath (Resolve-Path 'powerbi\SupplyChainLakehouse.pbip').Path"
for i in $(seq 1 60); do
  t=$(powershell.exe -NoProfile -Command "(Get-Process PBIDesktop -ErrorAction SilentlyContinue | Where-Object MainWindowTitle | ForEach-Object MainWindowTitle) -join ' | '")
  case "$t" in *SupplyChain*) break;; esac
  sleep 3
done
sleep 10
echo "titulo: $t"
"$PY" tools/screenshots/tela.py "$CAP" "SupplyChainLakehouse" || "$PY" tools/screenshots/tela.py "$CAP" "Power BI Desktop"

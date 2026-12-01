# Login OAuth (U2M) da Databricks CLI no workspace da Free Edition, pelo navegador padrão.
#
# Pede o endereço do workspace nesta janela (nunca pelo chat), normaliza para https://<host>, roda
# `databricks auth login` com o perfil "supply-chain-lakehouse" e grava o endereço só no ~/.databrickscfg
# (fora do repositório). O token OAuth fica no cache da CLI (~/.databricks/token-cache.json), também fora do repo.
#
# Uso: powershell -ExecutionPolicy Bypass -File tools/login-databricks.ps1
param([string]$Perfil = 'supply-chain-lakehouse')

$ErrorActionPreference = 'Stop'
Write-Host ''
Write-Host 'Login da Databricks CLI (Supply Chain Lakehouse)' -ForegroundColor Cyan
Write-Host 'Copie da barra de endereços do navegador o início da URL do workspace,'
Write-Host 'algo como https://dbc-....cloud.databricks.com (o resto da URL pode vir junto, eu corto).'
$url = Read-Host 'Endereço do workspace'
if ($url -notmatch '^(https?://)?([A-Za-z0-9.-]+\.databricks\.com)') {
    Write-Host 'Não reconheci um endereço *.databricks.com. Rode de novo.' -ForegroundColor Red
    Read-Host 'Enter para fechar'; exit 1
}
$hostUrl = 'https://' + $Matches[2]
Write-Host ''
Write-Host 'Vou abrir o navegador padrão para você confirmar o acesso. Volte aqui quando terminar.' -ForegroundColor Yellow
& databricks auth login --host $hostUrl --profile $Perfil
if ($LASTEXITCODE -ne 0) { Write-Host 'O login falhou.' -ForegroundColor Red; Read-Host 'Enter para fechar'; exit 1 }
& databricks current-user me --profile $Perfil -o json | Out-Null
if ($LASTEXITCODE -eq 0) { Write-Host 'Login OK. Pode fechar esta janela.' -ForegroundColor Green }
Start-Sleep -Seconds 3

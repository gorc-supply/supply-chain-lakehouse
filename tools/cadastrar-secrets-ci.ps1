# Cadastra no GitHub os 3 secrets do workflow manual (dbt-build-manual.yml) sem que nada passe pelo chat, por
# arquivo ou por log:
#   DATABRICKS_HOST e DATABRICKS_HTTP_PATH  lidos do perfil da Databricks CLI e da API de warehouses (em memória)
#   DATABRICKS_TOKEN                        colado por você num prompt oculto (PAT gerado na interface do Databricks)
# Os valores vão para o `gh secret set` pela entrada padrão.
#
# Uso: powershell -ExecutionPolicy Bypass -File tools/cadastrar-secrets-ci.ps1
param([string]$Repo = 'gorc-supply/supply-chain-lakehouse', [string]$Perfil = 'supply-chain-lakehouse')
$ErrorActionPreference = 'Stop'

function Set-SecretGitHub([string]$Nome, [string]$Valor) {
    $Valor | gh secret set $Nome -R $Repo
    if ($LASTEXITCODE -ne 0) { throw "falhou ao gravar $Nome" }
    Write-Host "  $Nome gravado" -ForegroundColor Green
}

Write-Host ''
Write-Host 'Secrets do CI (Supply Chain Lakehouse)' -ForegroundColor Cyan
$cfg = Get-Content (Join-Path $env:USERPROFILE '.databrickscfg') | Select-String -Pattern "^\[$Perfil\]" -Context 0, 4
$hostReal = ((($cfg.Context.PostContext | Where-Object { $_ -match '^host' }) -split '=', 2)[1]).Trim() -replace '^https://', ''
$wh = & databricks warehouses list -p $Perfil -o json | ConvertFrom-Json
$lista = @($wh); if ($wh.PSObject.Properties.Name -contains 'warehouses') { $lista = @($wh.warehouses) }
$path = "/sql/1.0/warehouses/$($lista[0].id)"

Write-Host 'Cole o token (PAT) do Databricks e tecle Enter. Nada aparece enquanto você cola.'
$seguro = Read-Host 'Token' -AsSecureString
$bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($seguro)
try { $token = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr) } finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr) }
if (-not $token.StartsWith('dapi')) { Write-Host 'Isso não parece um PAT do Databricks (começa com dapi). Nada foi gravado.' -ForegroundColor Red; Read-Host 'Enter para fechar'; exit 1 }

Set-SecretGitHub 'DATABRICKS_HOST' $hostReal
Set-SecretGitHub 'DATABRICKS_HTTP_PATH' $path
Set-SecretGitHub 'DATABRICKS_TOKEN' $token
$token = $null
Write-Host 'Pronto. Pode fechar esta janela.' -ForegroundColor Green
Start-Sleep 4

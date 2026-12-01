# Troca host e HTTP path do workspace Databricks nos arquivos do PBIP.
#
#   -Modo restaurar   placeholders -> valores reais (antes de abrir/atualizar no Power BI Desktop)
#   -Modo sanitizar   valores reais -> placeholders (ANTES DE TODO COMMIT) e confere que não sobrou nada
#   -Modo verificar   só confere (usado pelo CI e pelo check-secrets); sai com erro se achar valor real
#
# Os valores reais vêm do perfil da Databricks CLI (~/.databrickscfg) e da API de warehouses, só em memória,
# e também de tools/sensiveis.local.txt (IDs, e-mail). Nada é impresso.
#
# Uso: powershell -ExecutionPolicy Bypass -File tools/pbip-sanitize.ps1 -Modo sanitizar
param(
    [ValidateSet('restaurar', 'sanitizar', 'verificar')][string]$Modo = 'sanitizar',
    [string]$Perfil = 'supply-chain-lakehouse'
)
$ErrorActionPreference = 'Stop'
$raiz = Resolve-Path (Join-Path $PSScriptRoot '..')
$pbi = Join-Path $raiz 'powerbi'
$phHost = 'dbc-xxxxxxxx-xxxx.cloud.databricks.com'
$phPath = '/sql/1.0/warehouses/0000000000000000'

$casa = if ($env:USERPROFILE) { $env:USERPROFILE } else { $HOME }  # Windows ou Linux (CI)

function Get-ValoresReais {
    $cfg = Join-Path $casa '.databrickscfg'
    $hostReal = $null
    if (Test-Path $cfg) {
        $bloco = Get-Content $cfg | Select-String -Pattern "^\[$Perfil\]" -Context 0, 4
        if ($bloco) {
            $linha = $bloco.Context.PostContext | Where-Object { $_ -match '^host\s*=' } | Select-Object -First 1
            if ($linha) { $hostReal = (($linha -split '=', 2)[1]).Trim() -replace '^https://', '' -replace '/$', '' }
        }
    }
    $pathReal = $null
    try {
        if (-not (Get-Command databricks -ErrorAction SilentlyContinue)) { throw 'sem CLI' }
        $wh = & databricks warehouses list -p $Perfil -o json 2>$null | ConvertFrom-Json
        $lista = @($wh)
        if ($wh.PSObject.Properties.Name -contains 'warehouses') { $lista = @($wh.warehouses) }
        if ($lista.Count -gt 0) { $pathReal = "/sql/1.0/warehouses/$($lista[0].id)" }
    } catch { }
    $extras = @()
    $sens = Join-Path (Join-Path $raiz 'tools') 'sensiveis.local.txt'
    if (Test-Path $sens) { $extras = Get-Content $sens | Where-Object { $_ -and -not $_.StartsWith('#') } }
    return @{ Host = $hostReal; Path = $pathReal; Extras = $extras }
}

$arquivos = Get-ChildItem -Path $pbi -Recurse -File -Include *.tmdl, *.json, *.pbir, *.pbism, *.pbip |
    Where-Object { $_.FullName -notmatch '[\\/]\.pbi[\\/]' -and $_.FullName -notmatch 'sanitize-backup' }
$v = Get-ValoresReais

if ($Modo -eq 'restaurar') {
    if (-not $v.Host -or -not $v.Path) { Write-Host 'Não consegui ler host/HTTP path (rode tools/login-databricks.ps1).' -ForegroundColor Red; exit 1 }
    foreach ($f in $arquivos) {
        $t = [IO.File]::ReadAllText($f.FullName)
        $n = $t.Replace($phHost, $v.Host).Replace($phPath, $v.Path)
        if ($n -ne $t) { [IO.File]::WriteAllText($f.FullName, $n, (New-Object Text.UTF8Encoding($false))); Write-Host "restaurado: $($f.Name)" }
    }
    Write-Host 'Valores reais aplicados. NÃO commite antes de rodar -Modo sanitizar.' -ForegroundColor Yellow
    exit 0
}

if ($Modo -eq 'sanitizar') {
    foreach ($f in $arquivos) {
        $t = [IO.File]::ReadAllText($f.FullName)
        $n = $t
        if ($v.Host) { $n = $n.Replace($v.Host, $phHost) }
        if ($v.Path) { $n = $n.Replace($v.Path, $phPath) }
        $n = [regex]::Replace($n, '[A-Za-z0-9-]+\.cloud\.databricks\.com', $phHost)
        $n = [regex]::Replace($n, '/sql/1\.0/(warehouses|endpoints)/[0-9a-fA-F]{8,}', $phPath)
        if ($n -ne $t) { [IO.File]::WriteAllText($f.FullName, $n, (New-Object Text.UTF8Encoding($false))); Write-Host "sanitizado: $($f.Name)" }
    }
}

# verificação (sanitizar e verificar)
$achados = 0
foreach ($f in $arquivos) {
    $t = [IO.File]::ReadAllText($f.FullName)
    $termos = @($v.Host, $v.Path) + $v.Extras | Where-Object { $_ -and $_.Length -ge 4 }
    foreach ($termo in $termos) {
        if ($t.IndexOf($termo, [StringComparison]::OrdinalIgnoreCase) -ge 0) { Write-Host "VALOR REAL em $($f.Name) (termo '$($termo.Substring(0,3))…')" -ForegroundColor Red; $achados++ }
    }
    if ($t -match '[A-Za-z0-9-]+\.cloud\.databricks\.com' -and $t -notmatch [regex]::Escape($phHost)) { Write-Host "host em $($f.Name)" -ForegroundColor Red; $achados++ }
}
if ($achados -gt 0) { Write-Host 'pbip-sanitize: REPROVADO' -ForegroundColor Red; exit 1 }
Write-Host 'pbip-sanitize: PBIP sem host, HTTP path, IDs ou e-mail. OK.' -ForegroundColor Green
exit 0

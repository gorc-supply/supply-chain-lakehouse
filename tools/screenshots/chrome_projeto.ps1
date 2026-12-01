# Abre o Google Chrome instalado (não o Chromium do Playwright) num PERFIL SEPARADO do projeto, com a porta CDP
# só em 127.0.0.1, para os prints com máscara (cdpcap.py). Sem --enable-automation: o login do Google recusa
# navegadores marcados como automatizados ("Esse navegador ou app pode não ser seguro"), como o Chromium do
# Playwright. O perfil pessoal do Chrome não é tocado. Ver ADR-000.
# Uso: powershell -ExecutionPolicy Bypass -File tools/screenshots/chrome_projeto.ps1 [-Workspace] [-Url <url>]
param([switch]$Workspace, [string]$Url = 'about:blank', [int]$Porta = 9333)
$chrome = Join-Path $env:ProgramFiles 'Google\Chrome\Application\chrome.exe'
$perfil = Join-Path $env:LOCALAPPDATA 'supply-chain-lakehouse-playwright\chrome'
New-Item -ItemType Directory -Force $perfil | Out-Null
if ($Workspace) {
    $linha = Get-Content (Join-Path $env:USERPROFILE '.databrickscfg') | Select-String -Pattern '^\[supply-chain-lakehouse\]' -Context 0,3
    $Url = (($linha.Context.PostContext | Where-Object { $_ -match '^host' }) -split '=\s*')[1].Trim()
}
Start-Process -FilePath $chrome -ArgumentList @(
    "--user-data-dir=`"$perfil`"", "--remote-debugging-port=$Porta", '--remote-debugging-address=127.0.0.1',
    '--no-first-run', '--no-default-browser-check', '--window-size=1600,900', '--lang=pt-BR', $Url)

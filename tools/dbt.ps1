# Mesmo que tools/dbt.sh, para PowerShell. Uso: powershell -File tools/dbt.ps1 build --select staging
$py = Join-Path $env:USERPROFILE '.venvs\supply-chain-lakehouse\Scripts\python.exe'
Push-Location (Join-Path $PSScriptRoot '..\dbt')
try { & $py -c "import sys; sys.argv=['dbt']+sys.argv[1:]; from dbt.cli.main import cli; cli()" @args; $code = $LASTEXITCODE }
finally { Pop-Location }
exit $code

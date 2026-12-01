# Mesmo que tools/dbt.sh, para PowerShell. Uso: powershell -File tools/dbt.ps1 build --select staging
$raiz = Resolve-Path (Join-Path $PSScriptRoot '..')
$py = Join-Path $env:USERPROFILE '.venvs\supply-chain-lakehouse\Scripts\python.exe'
$env:PYTHONIOENCODING = 'utf-8'
Push-Location (Join-Path $raiz 'dbt')
try {
  $boot = "import sys; sys.path.insert(0, r'$raiz\tools'); import ambiente; ambiente.preparar(); sys.argv=['dbt']+sys.argv[1:]; from dbt.cli.main import cli; cli()"
  & $py -c $boot @args; $code = $LASTEXITCODE
} finally { Pop-Location }
exit $code

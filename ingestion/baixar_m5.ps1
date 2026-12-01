# Baixa o M5 (Kaggle, competição m5-forecasting-accuracy) para %USERPROFILE%\dados\m5\, fora do repo e do OneDrive.
#
# Pré-requisito: ter aceitado as regras da competição em
#   https://www.kaggle.com/competitions/m5-forecasting-accuracy/rules  (sem isso a API devolve 403)
# e gerado um API token em https://www.kaggle.com/settings  (seção API -> Generate New Token).
#
# O token é pedido num prompt oculto, convertido só em memória para $env:KAGGLE_API_TOKEN deste processo e
# nunca é impresso nem gravado (nada de kaggle.json ou access_token em disco).
# A rede do PC é lenta: o download é repetido até 15 vezes se cair.
#
# Uso: powershell -ExecutionPolicy Bypass -File ingestion/baixar_m5.ps1
$ErrorActionPreference = 'Stop'
$destino = Join-Path $env:USERPROFILE 'dados\m5'
$py = Join-Path $env:USERPROFILE '.venvs\supply-chain-lakehouse\Scripts\python.exe'
New-Item -ItemType Directory -Force $destino | Out-Null

Write-Host ''
Write-Host 'Download do M5 (Kaggle)' -ForegroundColor Cyan
Write-Host 'Cole o API token do Kaggle (começa com KGAT_) e tecle Enter. Nada aparece enquanto você cola.'
$seguro = Read-Host 'Token' -AsSecureString
$bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($seguro)
try { $env:KAGGLE_API_TOKEN = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr) }
finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr) }

$cli = "import sys; sys.argv=['kaggle']+sys.argv[1:]; from kaggle.cli import main; main()"
$ok = $false
for ($i = 1; $i -le 15 -and -not $ok; $i++) {
    Write-Host "Tentativa $i (a rede é lenta; pode levar ~20 min)..." -ForegroundColor Yellow
    & $py -c $cli competitions download -c m5-forecasting-accuracy -p $destino
    if ($LASTEXITCODE -eq 0 -and (Test-Path (Join-Path $destino 'm5-forecasting-accuracy.zip'))) {
        try {
            Add-Type -AssemblyName System.IO.Compression.FileSystem
            $z = [IO.Compression.ZipFile]::OpenRead((Join-Path $destino 'm5-forecasting-accuracy.zip')); $n = $z.Entries.Count; $z.Dispose()
            Write-Host "Zip íntegro com $n arquivos." -ForegroundColor Green; $ok = $true
        } catch { Write-Host 'Zip incompleto; tentando de novo.' -ForegroundColor Red; Start-Sleep 5 }
    } else { Start-Sleep 10 }
}
Remove-Item Env:KAGGLE_API_TOKEN -ErrorAction SilentlyContinue
if ($ok) { Write-Host 'Download concluído. Pode fechar esta janela.' -ForegroundColor Green; Start-Sleep 5; exit 0 }
Write-Host 'Não consegui baixar. Se apareceu 403, aceite as regras da competição e rode de novo.' -ForegroundColor Red
Read-Host 'Enter para fechar'; exit 1

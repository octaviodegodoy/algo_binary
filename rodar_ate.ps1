# Roda o bot na conta PRACTICE ate o horario dado, reiniciando se ele cair.
# Uso: powershell -ExecutionPolicy Bypass -File rodar_ate.ps1 -Ate "2026-12-21 09:00"
param([Parameter(Mandatory = $true)][string]$Ate)

Set-Location $PSScriptRoot
$fim = [datetime]::ParseExact($Ate, 'yyyy-MM-dd HH:mm', $null)
New-Item -ItemType Directory -Force logs | Out-Null
$log = "logs\bot_$(Get-Date -Format 'yyyyMMdd_HHmmss').log"

while ((Get-Date) -lt $fim) {
    "$(Get-Date -Format s) iniciando bot" | Out-File -Append -Encoding utf8 $log
    & .\.venv\Scripts\python.exe -u BOStrategiesBot.py --ate $Ate *>> $log
    "$(Get-Date -Format s) bot saiu (codigo $LASTEXITCODE)" | Out-File -Append -Encoding utf8 $log
    if ((Get-Date) -lt $fim) { Start-Sleep -Seconds 30 }
}
"$(Get-Date -Format s) fim" | Out-File -Append -Encoding utf8 $log

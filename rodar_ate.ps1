# Roda o bot na conta PRACTICE ate o horario dado, reiniciando se ele cair.
# Uso (em segundo plano):
#   Start-Process powershell -WindowStyle Minimized -ArgumentList '-NoProfile -ExecutionPolicy Bypass -File "C:\Users\degod\Dev\algo_binary\rodar_ate.ps1" -Ate "2026-12-21 09:00"'
param([Parameter(Mandatory = $true)][string]$Ate)

Set-Location $PSScriptRoot
$fim = [datetime]::ParseExact($Ate, 'yyyy-MM-dd HH:mm', $null)
New-Item -ItemType Directory -Force logs | Out-Null
$log = Join-Path $PSScriptRoot "logs\bot_$(Get-Date -Format 'yyyyMMdd_HHmmss').log"
$env:PYTHONIOENCODING = 'utf-8'
$falhas = 0

# Impede a suspensao do Windows so enquanto este script roda (volta ao normal quando ele termina).
# Nao muda as configuracoes de energia. Se for notebook, deixe na tomada.
Add-Type -Namespace Win32 -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);'
[Win32.Power]::SetThreadExecutionState([uint32]'0x80000001') | Out-Null  # ES_CONTINUOUS | ES_SYSTEM_REQUIRED

function Anotar($texto) { cmd /c "echo $(Get-Date -Format s) $texto>> `"$log`"" }

while ((Get-Date) -lt $fim) {
    Anotar "iniciando bot"
    $inicio = Get-Date
    # cmd faz o redirecionamento: bytes UTF-8 do Python, sem NativeCommandError do PowerShell
    cmd /c "`".venv\Scripts\python.exe`" -u BOStrategiesBot.py --ate `"$Ate`" >> `"$log`" 2>&1"
    Anotar "bot saiu (codigo $LASTEXITCODE)"
    if ((Get-Date) -ge $fim) { break }

    # Se cair logo no inicio varias vezes seguidas, e erro de codigo/config: para em vez de ficar logando na corretora
    if (((Get-Date) - $inicio).TotalSeconds -lt 120) { $falhas++ } else { $falhas = 0 }
    if ($falhas -ge 3) { Anotar "3 falhas seguidas logo no inicio, desistindo"; break }
    Start-Sleep -Seconds 60
}
Anotar "fim"

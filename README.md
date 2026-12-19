# algo_binary
Estratégias automatizadas de operações para opções binárias

Esse script deve acompanhar um arquivo texto na mesma pasta com o seguinte formato:
com o nome de config.txt

[GERAL]
active = EURUSD

login = login
password = pwd

# opcional: gestao anti-martingale
stake_inicial = 1
max_vitorias = 3

# opcional: velas da estrategia em segundos (300 = M5) e expiracao turbo em minutos
timeframe = 300
expiracao = 5

## Instalação (fork lukefeix da IQ Option API)

O pacote `iqoptionapi` do PyPI é de 2016 e não tem `stable_api`. O projeto original
(Lu-Yi-Hsun) não é mais mantido, então este bot usa o fork
[lukefeix/iqoptionapi](https://github.com/lukefeix/iqoptionapi), fixado num commit revisado.

Requer Python 3.10 ou superior.

```
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip uninstall -y websocket websocket-client iqoptionapi
pip install -r requirements.txt
```

## Teste rápido (conta PRACTICE)

```
python smoke_test.py            # login, saldo, ativos abertos, velas e payout (sem operar)
python smoke_test.py --trade    # faz também 1 operação digital de 1 USD na conta PRACTICE
```

O bot e o teste sempre usam a conta PRACTICE e abortam se ela não puder ser selecionada.
Nos fins de semana só os pares OTC (ex.: EURUSD-OTC) ficam abertos.

## Estratégia Ichimoku + RSI (M5, turbo)

Analisa cada vela M5 assim que ela fecha. **CALL** quando todas valem:

- RSI(9) subindo (maior que na vela anterior) e acima de 50
- Chikou acima do preço: fechamento atual > fechamento de 26 velas atrás
- Senkou Span A acima da Senkou Span B (nuvem projetada de alta)
- Tenkan cruzou a Kijun para cima nas últimas 3 velas e continua acima

**PUT**: o espelho exato. Entra com opção turbo de 5 minutos.

As digitais estão quebradas no fork atual (`buy_digital_spot` trava, `v2` dá "invalid instrument"),
por isso o bot usa turbo/binária (`operacao = 1`). Toda espera tem timeout.

Testes: `python -m unittest discover -s tests`

## Gestão de banca (anti-martingale)

- Começa com `stake_inicial` (padrão 1 USD).
- Vitória: dobra a próxima entrada. Derrota: volta para `stake_inicial`. Empate: mantém.
- `max_vitorias = 3` (padrão): depois de 3 vitórias seguidas, embolsa o lucro e volta para `stake_inicial`.
  `max_vitorias = 0`: continua dobrando enquanto ganhar.

## Rodar até um horário (conta PRACTICE)

```
Start-Process powershell -WindowStyle Minimized -ArgumentList '-NoProfile -ExecutionPolicy Bypass -File "C:\Users\degod\Dev\algo_binary\rodar_ate.ps1" -Ate "2026-12-21 09:00"'
```

- Log: `logs\bot_*.log` (acompanhar: `Get-Content logs\bot_*.log -Wait -Tail 30`)
- Parar: feche a janela minimizada do PowerShell, ou `Get-CimInstance Win32_Process -Filter "Name='python.exe'" | ? CommandLine -like '*BOStrategiesBot*' | % { Stop-Process -Id $_.ProcessId }` e depois a janela.
- O script impede a suspensão do Windows enquanto roda (sem mudar as configurações de energia). Notebook: deixe na tomada.

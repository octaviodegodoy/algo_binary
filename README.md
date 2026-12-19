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
max_vitorias = 0

# opcional: filtro Ichimoku (S/N) e timeframe das velas em segundos (300 = M5)
ichimoku = S
ichimoku_timeframe = 300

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

## Filtro Ichimoku

O sinal Donchian + Fractal (M1) só é aceito se o Ichimoku (9/26/52) do timeframe
`ichimoku_timeframe` (padrão M5) confirmar a mesma direção:

- **call**: preço acima da nuvem e Tenkan > Kijun
- **put**: preço abaixo da nuvem e Tenkan < Kijun
- preço dentro da nuvem: sinal descartado

Testes do indicador: `python -m unittest discover -s tests`

## Gestão de banca (anti-martingale)

- Começa com `stake_inicial` (padrão 1 USD).
- Vitória: dobra a próxima entrada. Derrota: volta para `stake_inicial`. Empate: mantém.
- `max_vitorias = 3`: depois de 3 vitórias seguidas, embolsa o lucro e volta para `stake_inicial`.
  `max_vitorias = 0` (padrão): continua dobrando enquanto ganhar.

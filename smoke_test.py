"""
Teste rapido da API (fork lukefeix) usando a conta PRACTICE.

Uso:
    python smoke_test.py            # so leitura: login, saldo, ativos abertos, velas, payout
    python smoke_test.py --trade    # tambem faz 1 CALL turbo de 1 USD (1 min) na conta PRACTICE

Le login/senha do mesmo config.txt usado pelo BOStrategiesBot.py.
Nunca opera na conta REAL: aborta se a conta selecionada nao for PRACTICE.
"""
import configparser
import sys
import time

from iqoptionapi.stable_api import IQ_Option

from indicators import VELAS_ESTRATEGIA, ichimoku_sinal
from trading import operar_turbo

CANDIDATOS = ['EURUSD', 'EURUSD-OTC', 'GBPUSD', 'GBPUSD-OTC']


def etapa(nome, ok, detalhe=''):
    print(f" [{'OK ' if ok else 'ERRO'}] {nome}{': ' + str(detalhe) if detalhe else ''}")
    return ok


def main():
    operar = '--trade' in sys.argv

    cfg = configparser.RawConfigParser()
    if not cfg.read('config.txt'):
        sys.exit(' config.txt nao encontrado nesta pasta.')
    api = IQ_Option(cfg.get('GERAL', 'login'), cfg.get('GERAL', 'password'))

    conectado, motivo = api.connect()
    if motivo == '2FA':
        api.connect_2fa(input(' Codigo SMS 2FA: ').strip())
        conectado = api.check_connect()
    if not etapa('Login', conectado, '' if conectado else motivo):
        sys.exit(1)

    api.change_balance('PRACTICE')
    modo = api.get_balance_mode()
    if not etapa('Conta PRACTICE selecionada', modo == 'PRACTICE', modo):
        sys.exit(1)
    etapa('Saldo PRACTICE', True, api.get_balance())

    abertos = api.get_all_open_time()
    turbo = [a for a in CANDIDATOS if abertos['turbo'].get(a, {}).get('open')]
    par = turbo[0] if turbo else None
    etapa('Ativos turbo abertos', par is not None, ', '.join(turbo) or 'nenhum')
    if par is None:
        sys.exit(1)

    velas = api.get_candles(par, 60, 6, time.time())
    etapa(f'get_candles {par}', bool(velas), f'{len(velas or [])} velas, ultimo close {velas[-1]["close"] if velas else "-"}')

    lucros = api.get_all_profit()
    etapa(f'Payout turbo {par}', bool(lucros.get(par, {}).get('turbo')), lucros.get(par, {}).get('turbo'))

    velas_m5 = api.get_candles(par, 300, VELAS_ESTRATEGIA + 1, time.time())
    direcao, det = ichimoku_sinal((velas_m5 or [])[:-1])
    if 'erro' in det:
        etapa(f'Sinal Ichimoku+RSI M5 {par}', False, det)
    else:
        etapa(f'Sinal Ichimoku+RSI M5 {par}', True,
              f"RSI {det['rsi']:.1f} (ant {det['rsi_anterior']:.1f}), "
              f"Chikou {'acima' if det['chikou'] > det['preco_26_atras'] else 'abaixo'}, "
              f"Senkou A {'>' if det['senkou_a'] > det['senkou_b'] else '<'} B, "
              f"TK cruzou cima {det['cruzou_cima']} baixo {det['cruzou_baixo']} -> {direcao}")

    if not operar:
        print('\n Teste de leitura concluido. Rode com --trade para testar uma operacao na conta PRACTICE.')
        return

    if api.get_balance_mode() != 'PRACTICE':
        sys.exit(' Conta mudou de PRACTICE, abortando antes de operar.')
    print(' Comprando CALL turbo 1 USD 1 min e aguardando resultado (ate ~2,5 min)...')
    r = operar_turbo(api, par, 1, 'call', 1)
    ok = r['resultado'] != 'error'
    etapa(f'Turbo {par} 1 USD call 1min (ordem {r["ordem"]})', ok,
          f"{r['resultado']} {r['lucro']}" + (' (estimado pelo saldo)' if r['estimado'] else ''))
    if not ok:
        sys.exit(1)


if __name__ == '__main__':
    main()

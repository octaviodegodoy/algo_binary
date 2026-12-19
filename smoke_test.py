"""
Teste rapido da API (fork lukefeix) usando a conta PRACTICE.

Uso:
    python smoke_test.py            # so leitura: login, saldo, ativos abertos, velas, payout
    python smoke_test.py --trade    # tambem faz 1 operacao digital de 1 USD na conta PRACTICE

Le login/senha do mesmo config.txt usado pelo BOStrategiesBot.py.
Nunca opera na conta REAL: aborta se a conta selecionada nao for PRACTICE.
"""
import configparser
import sys
import time

from iqoptionapi.stable_api import IQ_Option

from indicators import VELAS_ICHIMOKU, ichimoku, ichimoku_tendencia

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
    par = next((a for a in CANDIDATOS if abertos['digital'].get(a, {}).get('open')), None)
    etapa('Ativos digitais abertos', par is not None,
          ', '.join(a for a in CANDIDATOS if abertos['digital'].get(a, {}).get('open')) or 'nenhum')
    if par is None:
        sys.exit(1)

    velas = api.get_candles(par, 60, 6, time.time())
    etapa(f'get_candles {par}', bool(velas), f'{len(velas or [])} velas, ultimo close {velas[-1]["close"] if velas else "-"}')

    payout = api.get_digital_payout(par, 15)
    etapa(f'Payout digital {par}', bool(payout), payout)

    velas_m5 = api.get_candles(par, 300, VELAS_ICHIMOKU + 5, time.time())
    ich = ichimoku(velas_m5)
    etapa(f'Ichimoku M5 {par}', ich is not None,
          f"preco {ich['posicao']} da nuvem, tenkan {ich['tenkan']:.5f} / kijun {ich['kijun']:.5f}, "
          f"tendencia {ichimoku_tendencia(ich)}" if ich else f'{len(velas_m5 or [])} velas (precisa {VELAS_ICHIMOKU})')

    if not operar:
        print('\n Teste de leitura concluido. Rode com --trade para testar uma operacao na conta PRACTICE.')
        return

    if api.get_balance_mode() != 'PRACTICE':
        sys.exit(' Conta mudou de PRACTICE, abortando antes de operar.')
    status, ordem = api.buy_digital_spot(par, 1, 'call', 1)
    if not etapa(f'buy_digital_spot {par} 1 USD call 1min', status, ordem):
        sys.exit(1)
    print(' Aguardando resultado (ate ~2 min)...')
    inicio = time.time()
    while time.time() - inicio < 180:
        pronto, valor = api.check_win_digital_v2(ordem)
        if pronto:
            etapa('check_win_digital_v2', True, f'resultado {valor}')
            return
        time.sleep(1)
    etapa('check_win_digital_v2', False, 'sem resultado em 3 min')
    sys.exit(1)


if __name__ == '__main__':
    main()

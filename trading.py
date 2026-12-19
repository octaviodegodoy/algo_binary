"""
Operacoes turbo/binarias com timeout.

As digitais estao quebradas no fork lukefeix (buy_digital_spot trava, v2 da "invalid instrument"),
e check_win_v3 / check_win_v4 podem esperar para sempre. Aqui tudo tem prazo.
"""
import time


def resultado_turbo(api, ordem_id, expiracao_min, folga=90):
    """
    Espera o fechamento da opcao lendo a mensagem socket-option-closed.

    Retorna ('win' | 'loss' | 'equal', lucro) ou ('desconhecido', 0) se nao chegar a tempo.
    """
    prazo = time.time() + expiracao_min * 60 + folga
    while time.time() < prazo:
        msg = api.api.socket_option_closed.get(ordem_id)
        if msg:
            m = msg['msg']
            if m['win'] == 'equal':
                return 'equal', 0.0
            if m['win'] == 'loose':
                return 'loss', -float(m['sum'])
            return 'win', float(m['win_amount']) - float(m['sum'])
        time.sleep(0.5)
    return 'desconhecido', 0.0


def operar_turbo(api, par, valor, direcao, expiracao_min):
    """
    Compra turbo/binaria (api.buy ja tem timeout de 5 s) e espera o resultado.

    Se o resultado nao chegar, estima pela variacao do saldo (pode errar se outra
    coisa estiver operando na mesma conta) e marca com estimado=True.
    """
    saldo_antes = api.get_balance()
    ok, ordem_id = api.buy(valor, par, direcao, expiracao_min)
    if not ok:
        return {'resultado': 'error', 'lucro': 0.0, 'ordem': ordem_id, 'estimado': False}

    resultado, lucro = resultado_turbo(api, ordem_id, expiracao_min)
    estimado = False
    if resultado == 'desconhecido':
        estimado = True
        lucro = round(api.get_balance() - saldo_antes, 2)
        resultado = 'win' if lucro > 0 else 'loss' if lucro < 0 else 'equal'
    return {'resultado': resultado, 'lucro': lucro, 'ordem': ordem_id, 'estimado': estimado}

"""
Indicadores usados pelo BOStrategiesBot.

Ichimoku Kinko Hyo, parametros classicos 9 / 26 / 52 com deslocamento de 26 velas.
As velas vem de API.get_candles (lista de dicts com 'open', 'close', 'max', 'min'),
da mais antiga para a mais recente.
"""

TENKAN = 9
KIJUN = 26
SENKOU_B = 52
DESLOCAMENTO = 26

# Velas minimas: Senkou B (52) calculada 26 velas atras, mais a vela atual.
VELAS_ICHIMOKU = SENKOU_B + DESLOCAMENTO


def _meio(velas, periodo, fim):
    """(maxima + minima) / 2 das `periodo` velas que terminam no indice `fim` (inclusive)."""
    janela = velas[fim - periodo + 1:fim + 1]
    return (max(v['max'] for v in janela) + min(v['min'] for v in janela)) / 2


def ichimoku(velas):
    """
    Calcula o Ichimoku na ultima vela. Retorna None se nao houver velas suficientes.

    A nuvem "atual" e a Senkou A/B calculada DESLOCAMENTO velas atras (projetada ate agora).
    """
    if not velas or len(velas) < VELAS_ICHIMOKU:
        return None

    ultimo = len(velas) - 1
    origem = ultimo - DESLOCAMENTO  # vela cuja projecao forma a nuvem de agora

    tenkan = _meio(velas, TENKAN, ultimo)
    kijun = _meio(velas, KIJUN, ultimo)
    senkou_a = (_meio(velas, TENKAN, origem) + _meio(velas, KIJUN, origem)) / 2
    senkou_b = _meio(velas, SENKOU_B, origem)
    preco = velas[ultimo]['close']

    topo, base = max(senkou_a, senkou_b), min(senkou_a, senkou_b)
    if preco > topo:
        posicao = 'acima'
    elif preco < base:
        posicao = 'abaixo'
    else:
        posicao = 'dentro'

    return {
        'preco': preco,
        'tenkan': tenkan,
        'kijun': kijun,
        'senkou_a': senkou_a,
        'senkou_b': senkou_b,
        'posicao': posicao,
        # Chikou: fechamento atual comparado com o preco de 26 velas atras
        'chikou_alta': preco > velas[origem]['close'],
    }


def ichimoku_tendencia(ich):
    """
    'call' se a tendencia for de alta, 'put' se for de baixa, None se neutra.

    Alta:  preco acima da nuvem e Tenkan > Kijun.
    Baixa: preco abaixo da nuvem e Tenkan < Kijun.
    Preco dentro da nuvem = sem tendencia.
    """
    if ich is None:
        return None
    if ich['posicao'] == 'acima' and ich['tenkan'] > ich['kijun']:
        return 'call'
    if ich['posicao'] == 'abaixo' and ich['tenkan'] < ich['kijun']:
        return 'put'
    return None


def filtro_ichimoku(direcao, velas):
    """Mantem o sinal so se o Ichimoku confirmar a mesma direcao; senao retorna None."""
    if direcao is None:
        return None
    return direcao if ichimoku_tendencia(ichimoku(velas)) == direcao else None

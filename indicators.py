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


# ---------------------------------------------------------------------------
# Estrategia Ichimoku M5 + RSI (regras do projeto)
# ---------------------------------------------------------------------------

RSI_PERIODO = 9
JANELA_CRUZAMENTO = 3  # Tenkan deve ter cruzado a Kijun nas ultimas N velas
VELAS_ESTRATEGIA = 150  # folga para o RSI (Wilder) convergir


def rsi(fechamentos, periodo=RSI_PERIODO):
    """RSI de Wilder. Retorna a lista de valores (None ate ter `periodo` variacoes)."""
    valores = [None] * len(fechamentos)
    if len(fechamentos) <= periodo:
        return valores
    ganhos = perdas = 0.0
    for i in range(1, periodo + 1):
        d = fechamentos[i] - fechamentos[i - 1]
        ganhos += max(d, 0)
        perdas += max(-d, 0)
    media_g, media_p = ganhos / periodo, perdas / periodo

    def calc(g, p):
        return 100.0 if p == 0 else 100 - 100 / (1 + g / p)

    valores[periodo] = calc(media_g, media_p)
    for i in range(periodo + 1, len(fechamentos)):
        d = fechamentos[i] - fechamentos[i - 1]
        media_g = (media_g * (periodo - 1) + max(d, 0)) / periodo
        media_p = (media_p * (periodo - 1) + max(-d, 0)) / periodo
        valores[i] = calc(media_g, media_p)
    return valores


def ichimoku_sinal(velas, janela=JANELA_CRUZAMENTO):
    """
    Sinal nas velas FECHADAS (a ultima da lista deve ser a ultima vela fechada).

    CALL quando tudo isto vale na ultima vela:
      - RSI(9) subindo (maior que na vela anterior) e acima de 50
      - Chikou acima do preco: fechamento atual > fechamento de 26 velas atras
      - Senkou A acima da Senkou B (nuvem projetada a frente e de alta)
      - Tenkan cruzou a Kijun para cima nas ultimas `janela` velas e continua acima
    PUT: o espelho exato.

    Retorna (direcao ou None, detalhes).
    """
    minimo = SENKOU_B + janela + 1
    if not velas or len(velas) < max(minimo, DESLOCAMENTO + 2, RSI_PERIODO + 2):
        return None, {'erro': 'velas insuficientes', 'velas': len(velas or [])}

    ultimo = len(velas) - 1
    fech = [v['close'] for v in velas]
    r = rsi(fech)

    tk = {i: _meio(velas, TENKAN, i) for i in range(ultimo - janela, ultimo + 1)}
    kj = {i: _meio(velas, KIJUN, i) for i in range(ultimo - janela, ultimo + 1)}
    senkou_a = (tk[ultimo] + kj[ultimo]) / 2
    senkou_b = _meio(velas, SENKOU_B, ultimo)

    cruzou_cima = any(tk[i - 1] <= kj[i - 1] and tk[i] > kj[i] for i in range(ultimo - janela + 1, ultimo + 1))
    cruzou_baixo = any(tk[i - 1] >= kj[i - 1] and tk[i] < kj[i] for i in range(ultimo - janela + 1, ultimo + 1))

    detalhes = {
        'rsi': r[ultimo], 'rsi_anterior': r[ultimo - 1],
        'chikou': fech[ultimo], 'preco_26_atras': fech[ultimo - DESLOCAMENTO],
        'senkou_a': senkou_a, 'senkou_b': senkou_b,
        'tenkan': tk[ultimo], 'kijun': kj[ultimo],
        'cruzou_cima': cruzou_cima, 'cruzou_baixo': cruzou_baixo,
    }
    if r[ultimo] is None or r[ultimo - 1] is None:
        return None, detalhes

    call = (r[ultimo] > r[ultimo - 1] and r[ultimo] > 50
            and fech[ultimo] > fech[ultimo - DESLOCAMENTO]
            and senkou_a > senkou_b
            and cruzou_cima and tk[ultimo] > kj[ultimo])
    put = (r[ultimo] < r[ultimo - 1] and r[ultimo] < 50
           and fech[ultimo] < fech[ultimo - DESLOCAMENTO]
           and senkou_a < senkou_b
           and cruzou_baixo and tk[ultimo] < kj[ultimo])
    return ('call' if call else 'put' if put else None), detalhes

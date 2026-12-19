import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from indicators import (VELAS_ICHIMOKU, filtro_ichimoku, ichimoku, ichimoku_sinal,  # noqa: E402
                        ichimoku_tendencia, rsi)


def serie(precos):
    return [{'open': p, 'close': p, 'max': p + 0.5, 'min': p - 0.5} for p in precos]


class IchimokuTest(unittest.TestCase):
    def test_poucas_velas(self):
        self.assertIsNone(ichimoku(serie(range(VELAS_ICHIMOKU - 1))))
        self.assertIsNone(ichimoku_tendencia(None))

    def test_alta(self):
        ich = ichimoku(serie(range(100)))
        self.assertEqual(ich['posicao'], 'acima')
        self.assertGreater(ich['tenkan'], ich['kijun'])
        self.assertEqual(ichimoku_tendencia(ich), 'call')

    def test_baixa(self):
        ich = ichimoku(serie(range(100, 0, -1)))
        self.assertEqual(ich['posicao'], 'abaixo')
        self.assertEqual(ichimoku_tendencia(ich), 'put')

    def test_valores_conhecidos(self):
        # precos 0..99, max = p+0.5, min = p-0.5; ultima vela 99, origem da nuvem = 73
        ich = ichimoku(serie(range(100)))
        self.assertAlmostEqual(ich['tenkan'], (99.5 + 90.5) / 2)
        self.assertAlmostEqual(ich['kijun'], (99.5 + 73.5) / 2)
        self.assertAlmostEqual(ich['senkou_b'], (73.5 + 21.5) / 2)
        self.assertAlmostEqual(ich['senkou_a'], ((73.5 + 64.5) / 2 + (73.5 + 47.5) / 2) / 2)

    def test_lateral_dentro_da_nuvem(self):
        precos = [100 + (i % 2) * 0.1 for i in range(100)]
        self.assertIsNone(ichimoku_tendencia(ichimoku(serie(precos))))

    def test_filtro(self):
        alta = serie(range(100))
        self.assertEqual(filtro_ichimoku('call', alta), 'call')
        self.assertIsNone(filtro_ichimoku('put', alta))
        self.assertIsNone(filtro_ichimoku(None, alta))



def passeio(seed, n=150):
    """Passeio aleatorio deterministico com velas OHLC."""
    rnd = random.Random(seed)
    p, out = 100.0, []
    for _ in range(n):
        o = p
        p = p + rnd.gauss(0.02, 0.3)
        out.append({'open': o, 'close': p,
                    'max': max(o, p) + abs(rnd.gauss(0, 0.1)), 'min': min(o, p) - abs(rnd.gauss(0, 0.1))})
    return out


def espelho(velas, eixo=200.0):
    return [{'open': eixo - v['open'], 'close': eixo - v['close'], 'max': eixo - v['min'], 'min': eixo - v['max']}
            for v in velas]


class EstrategiaTest(unittest.TestCase):
    def test_rsi_extremos(self):
        self.assertAlmostEqual(rsi(list(range(30)))[-1], 100.0)
        self.assertAlmostEqual(rsi(list(range(30, 0, -1)))[-1], 0.0)
        self.assertIsNone(rsi([1, 2, 3])[-1])

    def test_rsi_valor_conhecido(self):
        # altas e quedas de 1 alternadas -> RSI perto de 50
        precos = [100 + (i % 2) for i in range(60)]
        self.assertAlmostEqual(rsi(precos)[-1], 50, delta=5)

    def test_poucas_velas(self):
        self.assertIsNone(ichimoku_sinal(serie(range(40)))[0])

    def test_tendencia_antiga_sem_cruzamento(self):
        # alta constante: Tenkan > Kijun ha muito tempo, sem cruzamento recente -> sem sinal
        self.assertIsNone(ichimoku_sinal(serie(range(150)))[0])

    def test_call_confere_todas_as_regras(self):
        direcao, det = ichimoku_sinal(passeio(110))
        self.assertEqual(direcao, 'call')
        self.assertGreater(det['rsi'], det['rsi_anterior'])
        self.assertGreater(det['rsi'], 50)
        self.assertGreater(det['chikou'], det['preco_26_atras'])
        self.assertGreater(det['senkou_a'], det['senkou_b'])
        self.assertTrue(det['cruzou_cima'])

    def test_put_e_o_espelho_do_call(self):
        self.assertEqual(ichimoku_sinal(espelho(passeio(110)))[0], 'put')
        self.assertEqual(ichimoku_sinal(passeio(144))[0], 'put')
        self.assertEqual(ichimoku_sinal(espelho(passeio(144)))[0], 'call')


if __name__ == '__main__':
    unittest.main()

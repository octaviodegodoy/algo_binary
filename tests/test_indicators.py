import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from indicators import VELAS_ICHIMOKU, filtro_ichimoku, ichimoku, ichimoku_tendencia  # noqa: E402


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


if __name__ == '__main__':
    unittest.main()

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from staking import AntiMartingale  # noqa: E402


class AntiMartingaleTest(unittest.TestCase):
    def test_sem_limite(self):
        s = AntiMartingale(1, 0)
        self.assertEqual(s.valor, 1)
        self.assertEqual([s.registrar(r) for r in ['win', 'win', 'win', 'win', 'loss', 'win']],
                         [2, 4, 8, 16, 1, 2])

    def test_limite_3(self):
        s = AntiMartingale(1, 3)
        self.assertEqual([s.registrar(r) for r in ['win', 'win', 'win', 'win', 'loss']],
                         [2, 4, 1, 2, 1])

    def test_empate_mantem(self):
        s = AntiMartingale(1, 3)
        self.assertEqual([s.registrar(r) for r in ['win', 'equal', 'win', 'win']], [2, 2, 4, 1])


if __name__ == '__main__':
    unittest.main()

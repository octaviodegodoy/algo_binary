import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from configuracao import carregar  # noqa: E402


class ConfiguracaoTest(unittest.TestCase):
    def _arquivo(self, texto):
        f = tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False)
        f.write(texto)
        f.close()
        self.addCleanup(os.unlink, f.name)
        return f.name

    def test_padroes(self):
        c = carregar(self._arquivo('[GERAL]\nlogin = a\npassword = b\n'))
        self.assertEqual((c['stake_inicial'], c['max_vitorias'], c['timeframe'], c['expiracao']), (1.0, 3, 300, 5))

    def test_valores_do_arquivo(self):
        c = carregar(self._arquivo('[GERAL]\nlogin = a\npassword = b\nstake_inicial = 2\nmax_vitorias = 0\n'
                                   'timeframe = 60\nexpiracao = 1\nsorosgale = S\n'))
        self.assertEqual((c['stake_inicial'], c['max_vitorias'], c['timeframe'], c['expiracao']), (2.0, 0, 60, 1))

    def test_sem_arquivo(self):
        with self.assertRaises(FileNotFoundError):
            carregar('nao_existe.txt')


if __name__ == '__main__':
    unittest.main()

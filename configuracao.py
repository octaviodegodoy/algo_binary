"""Leitura do config.txt (secao [GERAL])."""
import configparser


def carregar(caminho='config.txt'):
    arquivo = configparser.RawConfigParser()
    if not arquivo.read(caminho):
        raise FileNotFoundError(caminho)
    g = 'GERAL'
    return {
        'login': arquivo.get(g, 'login'),
        'password': arquivo.get(g, 'password'),
        # Anti-martingale: valor inicial e vitorias seguidas antes de voltar ao inicial (0 = sem limite)
        'stake_inicial': float(arquivo.get(g, 'stake_inicial', fallback='1')),
        'max_vitorias': int(arquivo.get(g, 'max_vitorias', fallback='3')),
        # Estrategia Ichimoku + RSI: timeframe das velas (s) e expiracao da opcao turbo (min)
        'timeframe': int(arquivo.get(g, 'timeframe', fallback='300')),
        'expiracao': int(arquivo.get(g, 'expiracao', fallback='5')),
    }

"""
Gestao de banca anti-martingale (dobra apos vitoria).

- Comeca em `inicial` (ex.: 1 USD).
- Vitoria: dobra o valor da proxima entrada.
- Derrota: volta para `inicial`.
- Empate: mantem o valor.
- `max_vitorias` > 0: depois de N vitorias seguidas, embolsa o lucro e volta para `inicial`.
  `max_vitorias` = 0: sem limite, continua dobrando enquanto ganhar.
"""


class AntiMartingale:
    def __init__(self, inicial=1.0, max_vitorias=0):
        self.inicial = float(inicial)
        self.max_vitorias = int(max_vitorias)
        self.valor = self.inicial
        self.sequencia = 0

    def registrar(self, resultado):
        if resultado == 'win':
            self.sequencia += 1
            if self.max_vitorias and self.sequencia >= self.max_vitorias:
                self.reset()
            else:
                self.valor = round(self.valor * 2, 2)
        elif resultado == 'loss':
            self.reset()
        # 'equal': mantem valor e sequencia
        return self.valor

    def reset(self):
        self.valor = self.inicial
        self.sequencia = 0

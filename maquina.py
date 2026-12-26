"""Regras da máquina de refrigerante. Todos os valores são em centavos."""

from decimal import Decimal, InvalidOperation
from functools import lru_cache

PRECO = 550

# Notas e moedas aceitas, com a quantidade que começa no caixa.
CAIXA_INICIAL = {
    10000: 0,
    5000: 10,
    2000: 10,
    1000: 0,
    500: 10,
    200: 10,
    100: 10,
    50: 10,
    25: 0,
    10: 10,
    5: 10,
}


class ValorInvalido(Exception):
    """O valor não corresponde a uma nota ou moeda aceita."""


class SaldoInsuficiente(Exception):
    """O cliente ainda não pagou o preço do refrigerante."""


class SemTroco(Exception):
    """O caixa não tem notas e moedas para formar o troco."""


def ler_valor(texto):
    """Converte textos como "5", "0,50" ou "R$ 2" para centavos."""
    limpo = texto.upper().replace("R$", "").strip().replace(",", ".")
    try:
        centavos = Decimal(limpo) * 100
    except InvalidOperation:
        raise ValorInvalido(texto) from None
    if not centavos.is_finite() or centavos != int(centavos):
        raise ValorInvalido(texto)
    return int(centavos)


def formatar(centavos):
    """Formata centavos como dinheiro: 550 vira "R$ 5,50"."""
    return f"R$ {centavos // 100},{centavos % 100:02d}"


def calcular_troco(valor, caixa):
    """Escolhe as notas e moedas do troco, das maiores para as menores.

    Devolve {valor: quantidade}, ou None se o caixa não consegue formar o valor.
    Quando a nota maior não leva a um troco exato, tenta com menos notas dela:
    sem moedas de R$ 1, por exemplo, R$ 6 sai como três notas de R$ 2.
    """
    disponiveis = sorted((v for v in caixa if caixa[v] > 0), reverse=True)

    @lru_cache(maxsize=None)
    def buscar(indice, resto):
        if resto == 0:
            return ()
        if indice == len(disponiveis):
            return None
        atual = disponiveis[indice]
        for quantidade in range(min(caixa[atual], resto // atual), -1, -1):
            restante = buscar(indice + 1, resto - quantidade * atual)
            if restante is not None:
                return ((atual, quantidade),) * (quantidade > 0) + restante
        return None

    troco = buscar(0, valor)
    return None if troco is None else dict(troco)


class Maquina:
    def __init__(self, preco=PRECO, caixa=None):
        self.preco = preco
        self.caixa = dict(CAIXA_INICIAL if caixa is None else caixa)
        self.inserido = {}
        self.total_vendido = 0

    @property
    def pago(self):
        return sum(valor * quantidade for valor, quantidade in self.inserido.items())

    @property
    def falta(self):
        return max(self.preco - self.pago, 0)

    def inserir(self, valor):
        if valor not in self.caixa:
            raise ValorInvalido(valor)
        self.inserido[valor] = self.inserido.get(valor, 0) + 1

    def cancelar(self):
        """Devolve exatamente as notas e moedas que o cliente inseriu."""
        devolvido, self.inserido = self.inserido, {}
        return devolvido

    def comprar(self):
        """Conclui a venda e devolve o troco. Se falhar, nada muda no caixa."""
        if self.falta:
            raise SaldoInsuficiente(self.falta)

        # O dinheiro do cliente entra no caixa e já pode servir de troco.
        caixa = dict(self.caixa)
        for valor, quantidade in self.inserido.items():
            caixa[valor] += quantidade

        troco = calcular_troco(self.pago - self.preco, caixa)
        if troco is None:
            raise SemTroco()
        for valor, quantidade in troco.items():
            caixa[valor] -= quantidade

        self.caixa = caixa
        self.inserido = {}
        self.total_vendido += self.preco
        return troco

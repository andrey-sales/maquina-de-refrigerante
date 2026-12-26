from decimal import Decimal, InvalidOperation
from functools import lru_cache

PRECO = 550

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
    pass


class SaldoInsuficiente(Exception):
    pass


class SemTroco(Exception):
    pass


def ler_valor(texto):
    limpo = texto.upper().replace("R$", "").strip().replace(",", ".")
    try:
        centavos = Decimal(limpo) * 100
    except InvalidOperation:
        raise ValorInvalido(texto) from None
    if not centavos.is_finite() or centavos != int(centavos):
        raise ValorInvalido(texto)
    return int(centavos)


def formatar(centavos):
    return f"R$ {centavos // 100},{centavos % 100:02d}"


def descrever(dinheiro):
    linhas = []
    for valor, quantidade in sorted(dinheiro.items(), reverse=True):
        tipo = "nota" if valor >= 200 else "moeda"
        plural = "s" if quantidade > 1 else ""
        linhas.append(f"{quantidade} {tipo}{plural} de {formatar(valor)}")
    return "\n".join(linhas)


def calcular_troco(valor, caixa):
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
        devolvido, self.inserido = self.inserido, {}
        return devolvido

    def comprar(self):
        if self.falta:
            raise SaldoInsuficiente(self.falta)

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

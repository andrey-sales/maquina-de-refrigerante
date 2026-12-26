import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import main
from maquina import (
    CAIXA_INICIAL,
    Maquina,
    SaldoInsuficiente,
    SemTroco,
    ValorInvalido,
    calcular_troco,
    formatar,
    ler_valor,
)


def total(dinheiro):
    return sum(valor * quantidade for valor, quantidade in dinheiro.items())


class TestValores(unittest.TestCase):
    def test_le_virgula_ponto_e_cifrao(self):
        for texto, esperado in [("5", 500), ("0,50", 50), ("0.05", 5), (" R$ 2 ", 200)]:
            self.assertEqual(ler_valor(texto), esperado)

    def test_recusa_texto_que_nao_e_dinheiro(self):
        for texto in ["", "abc", "nan", "inf", "0,001", "1,2,3"]:
            with self.subTest(texto), self.assertRaises(ValorInvalido):
                ler_valor(texto)

    def test_formata(self):
        self.assertEqual(formatar(550), "R$ 5,50")
        self.assertEqual(formatar(5), "R$ 0,05")


class TestTroco(unittest.TestCase):
    def test_troco_zero(self):
        self.assertEqual(calcular_troco(0, CAIXA_INICIAL), {})

    def test_usa_as_maiores_primeiro(self):
        self.assertEqual(
            calcular_troco(9450, CAIXA_INICIAL), {5000: 1, 2000: 2, 200: 2, 50: 1}
        )

    def test_troca_a_nota_maior_quando_ela_nao_fecha(self):
        self.assertEqual(calcular_troco(600, {500: 1, 200: 3}), {200: 3})

    def test_sem_troco(self):
        self.assertIsNone(calcular_troco(450, {500: 10, 200: 10}))


class TestMaquina(unittest.TestCase):
    def pagar(self, maquina, *valores):
        for valor in valores:
            maquina.inserir(valor)

    def test_todas_as_notas_aceitas_dao_o_troco_certo(self):
        for nota in (1000, 2000, 5000, 10000):
            with self.subTest(nota):
                maquina = Maquina()
                self.pagar(maquina, nota)
                self.assertEqual(total(maquina.comprar()), nota - 550)

    def test_recusa_valor_que_nao_existe(self):
        maquina = Maquina()
        with self.assertRaises(ValorInvalido):
            maquina.inserir(300)
        self.assertEqual(maquina.pago, 0)

    def test_moedas_de_dez_centavos_fecham_o_valor_exato(self):
        maquina = Maquina()
        self.pagar(maquina, 500, 10, 10, 10, 10, 10)
        self.assertEqual(maquina.falta, 0)
        self.assertEqual(maquina.comprar(), {})

    def test_nao_vende_sem_pagamento(self):
        maquina = Maquina()
        self.pagar(maquina, 500)
        with self.assertRaises(SaldoInsuficiente):
            maquina.comprar()

    def test_caixa_cresce_o_preco_a_cada_venda(self):
        maquina = Maquina()
        antes = total(maquina.caixa)
        self.pagar(maquina, 2000)
        maquina.comprar()
        self.assertEqual(total(maquina.caixa), antes + 550)
        self.assertEqual(maquina.caixa[2000], 11)
        self.assertEqual(maquina.total_vendido, 550)

    def test_sem_troco_nao_altera_a_maquina(self):
        maquina = Maquina(caixa={5000: 0, 2000: 1})
        self.pagar(maquina, 5000)
        with self.assertRaises(SemTroco):
            maquina.comprar()
        self.assertEqual(maquina.caixa, {5000: 0, 2000: 1})
        self.assertEqual(maquina.total_vendido, 0)
        self.assertEqual(maquina.cancelar(), {5000: 1})

    def test_vende_ate_acabar_o_troco(self):
        maquina = Maquina()
        antes, vendas = total(maquina.caixa), 0
        while True:
            self.pagar(maquina, 10000)
            try:
                maquina.comprar()
            except SemTroco:
                break
            vendas += 1
        self.assertGreater(vendas, 0)
        self.assertEqual(total(maquina.caixa), antes + vendas * 550)
        self.assertTrue(all(quantidade >= 0 for quantidade in maquina.caixa.values()))


class TestTerminal(unittest.TestCase):
    def rodar(self, *entradas):
        saida = io.StringIO()
        with patch("builtins.input", side_effect=[*entradas, EOFError]):
            with redirect_stdout(saida):
                main.main()
        return saida.getvalue()

    def test_dois_clientes(self):
        saida = self.rodar("10", "3", "abc", "5", "0,50", "sair")
        self.assertIn("Seu troco: R$ 4,50", saida)
        self.assertIn("2 notas de R$ 2,00", saida)
        self.assertEqual(saida.count("inválida"), 2)
        self.assertIn("Total vendido: R$ 11,00", saida)

    def test_cancelar_e_fechar_devolvem_o_dinheiro(self):
        for fim in (["cancelar"], ["sair"], []):
            with self.subTest(fim):
                saida = self.rodar("5", *fim)
                self.assertIn("1 nota de R$ 5,00", saida)
                self.assertIn("Total vendido: R$ 0,00", saida)


if __name__ == "__main__":
    unittest.main()

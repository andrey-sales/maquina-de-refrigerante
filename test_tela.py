import tkinter as tk
import unittest

from maquina import Maquina
from tela import Tela


class TestTela(unittest.TestCase):
    def abrir(self, maquina=None):
        try:
            janela = tk.Tk()
        except tk.TclError:
            self.skipTest("sem ambiente gráfico")
        janela.withdraw()
        self.addCleanup(janela.destroy)
        return Tela(janela, maquina)

    def test_comeca_sem_poder_comprar(self):
        tela = self.abrir()
        self.assertEqual(len(tela.botoes_dinheiro), 11)
        self.assertFalse(tela.botao_comprar.ativo)
        self.assertFalse(tela.botao_cancelar.ativo)

    def test_compra_com_troco(self):
        tela = self.abrir()
        tela.botoes_dinheiro[500].invoke()
        self.assertEqual(tela.mensagem.cget("text"), "Faltam R$ 0,50")
        tela.botoes_dinheiro[500].invoke()
        tela.botoes_dinheiro[10000].invoke()
        self.assertEqual(tela.maquina.pago, 1000)
        tela.botao_comprar.invoke()
        self.assertEqual(
            tela.bandeja.cget("text"),
            "Troco: R$ 4,50\n2 notas de R$ 2,00\n1 moeda de R$ 0,50",
        )
        self.assertTrue(tela.vitrine.find_withtag("entregue"))
        self.assertEqual(tela.valor.cget("text"), "Pago: R$ 0,00")
        tela.botoes_dinheiro[100].invoke()
        self.assertFalse(tela.vitrine.find_withtag("entregue"))

    def test_cancelar_devolve_o_dinheiro(self):
        tela = self.abrir()
        tela.botoes_dinheiro[200].invoke()
        tela.botao_cancelar.invoke()
        self.assertIn("1 nota de R$ 2,00", tela.bandeja.cget("text"))
        self.assertEqual(tela.maquina.pago, 0)

    def test_sem_troco_devolve_o_dinheiro(self):
        tela = self.abrir(Maquina(caixa={5000: 0}))
        tela.botoes_dinheiro[5000].invoke()
        tela.botao_comprar.invoke()
        self.assertEqual(tela.mensagem.cget("text"), "Sem troco para esse valor")
        self.assertIn("1 nota de R$ 50,00", tela.bandeja.cget("text"))
        self.assertEqual(tela.maquina.total_vendido, 0)


if __name__ == "__main__":
    unittest.main()

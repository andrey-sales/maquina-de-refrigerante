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

    def apertar(self, tela, texto):
        for botao in tela.botoes_dinheiro:
            if botao.cget("text") == texto:
                return botao.invoke()
        self.fail(f"botão {texto} não encontrado")

    def test_comeca_sem_poder_comprar(self):
        tela = self.abrir()
        self.assertEqual(len(tela.botoes_dinheiro), 11)
        self.assertEqual(str(tela.botao_comprar.cget("state")), "disabled")
        self.assertEqual(str(tela.botao_cancelar.cget("state")), "disabled")

    def test_compra_com_troco(self):
        tela = self.abrir()
        self.apertar(tela, "R$ 5,00")
        self.assertEqual(tela.mensagem.cget("text"), "Faltam R$ 0,50")
        self.apertar(tela, "R$ 5,00")
        self.assertEqual(str(tela.botoes_dinheiro[0].cget("state")), "disabled")
        tela.botao_comprar.invoke()
        self.assertEqual(
            tela.bandeja.cget("text"),
            "Troco: R$ 4,50\n2 notas de R$ 2,00\n1 moeda de R$ 0,50",
        )
        self.assertTrue(tela.vitrine.find_withtag("entregue"))
        self.assertEqual(tela.valor.cget("text"), "Pago: R$ 0,00")
        self.apertar(tela, "R$ 1,00")
        self.assertFalse(tela.vitrine.find_withtag("entregue"))

    def test_cancelar_devolve_o_dinheiro(self):
        tela = self.abrir()
        self.apertar(tela, "R$ 2,00")
        tela.botao_cancelar.invoke()
        self.assertIn("1 nota de R$ 2,00", tela.bandeja.cget("text"))
        self.assertEqual(tela.maquina.pago, 0)

    def test_sem_troco_devolve_o_dinheiro(self):
        tela = self.abrir(Maquina(caixa={5000: 0}))
        self.apertar(tela, "R$ 50,00")
        tela.botao_comprar.invoke()
        self.assertEqual(tela.mensagem.cget("text"), "Sem troco para esse valor")
        self.assertIn("1 nota de R$ 50,00", tela.bandeja.cget("text"))
        self.assertEqual(tela.maquina.total_vendido, 0)


if __name__ == "__main__":
    unittest.main()

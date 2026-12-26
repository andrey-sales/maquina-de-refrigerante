import tkinter as tk
from pathlib import Path

from maquina import Maquina, SemTroco, descrever, formatar

IMAGENS = Path(__file__).parent / "imagens"

CORPO = "#1b1f2b"
PAINEL = "#0d1018"
CLARO = "#f4ede4"
SUAVE = "#8a92a8"
DESTAQUE = "#f2a48f"
APAGADO = "#59617a"
ESCURO = "#2b2118"
FONTE = "Segoe UI"


class Botao(tk.Label):
    def __init__(self, pai, texto, comando, imagem, imagem_inativa, cor, tamanho=10):
        super().__init__(
            pai,
            text=texto,
            compound="center",
            bg=CORPO,
            font=(FONTE, tamanho, "bold"),
            borderwidth=0,
            highlightthickness=1,
            highlightbackground=CORPO,
            highlightcolor=CORPO,
        )
        self.comando = comando
        self.imagens = {True: imagem, False: imagem_inativa}
        self.cor = cor
        self.bind("<Button-1>", lambda evento: self.invoke())
        self.bind("<Return>", lambda evento: self.invoke())
        self.bind("<space>", lambda evento: self.invoke())
        self.bind("<<TraverseIn>>", lambda evento: self.config(highlightcolor=DESTAQUE))
        self.bind("<FocusOut>", lambda evento: self.config(highlightcolor=CORPO))
        self.ativar(True)

    def ativar(self, ativo):
        self.ativo = ativo
        self.config(
            image=self.imagens[ativo],
            fg=self.cor if ativo else APAGADO,
            cursor="hand2" if ativo else "",
            takefocus=ativo,
        )

    def invoke(self):
        if self.ativo:
            self.comando()


class Tela:
    def __init__(self, janela, maquina=None):
        self.maquina = maquina or Maquina()
        self.botoes_dinheiro = {}
        self.imagens = {
            arquivo.stem: tk.PhotoImage(master=janela, file=arquivo)
            for arquivo in IMAGENS.glob("*.png")
        }

        janela.title("Máquina de Refrigerante")
        janela.resizable(False, False)

        self.vitrine = tk.Canvas(janela, width=760, height=640, highlightthickness=0)
        self.vitrine.pack()
        self.vitrine.create_image(0, 0, image=self.imagens["fundo"], anchor="nw")
        for y in (175, 311, 447):
            self.escrever(208, y, formatar(self.maquina.preco), CLARO, 9, "center")

        self.criar_visor()
        self.criar_dinheiro()
        self.criar_acoes()
        self.atualizar(f"Refrigerante: {formatar(self.maquina.preco)}")

    def escrever(self, x, y, texto, cor, tamanho, ancora="nw"):
        self.vitrine.create_text(
            x, y, text=texto, fill=cor, font=(FONTE, tamanho, "bold"), anchor=ancora
        )

    def posicionar(self, x, y, elemento, ancora="nw", **tamanho):
        self.vitrine.create_window(x, y, window=elemento, anchor=ancora, **tamanho)

    def criar_texto(self, cor, fonte):
        return tk.Label(
            self.vitrine, bg=PAINEL, fg=cor, font=fonte, anchor="nw", justify="left"
        )

    def criar_visor(self):
        self.mensagem = self.criar_texto(DESTAQUE, (FONTE, 11))
        self.posicionar(408, 54, self.mensagem, width=288)
        self.valor = self.criar_texto(CLARO, (FONTE, 22, "bold"))
        self.posicionar(408, 80, self.valor, width=288)
        self.bandeja = self.criar_texto(CLARO, (FONTE, 9))
        self.posicionar(408, 442, self.bandeja, width=288, height=148)

    def criar_dinheiro(self):
        valores = sorted(self.maquina.caixa, reverse=True)
        self.escrever(392, 146, "Notas", SUAVE, 10)
        for posicao, valor in enumerate(v for v in valores if v >= 200):
            x = 442 + posicao % 3 * 110
            y = 192 + posicao // 3 * 48
            self.criar_dinheiro_botao(x, y, valor, formatar(valor), "nota", CLARO)

        self.escrever(392, 272, "Moedas", SUAVE, 10)
        for posicao, valor in enumerate(v for v in valores if v < 200):
            texto = formatar(valor).removeprefix("R$ ")
            x = 420 + posicao * 66
            self.criar_dinheiro_botao(x, 324, valor, texto, "moeda", ESCURO)

    def criar_dinheiro_botao(self, x, y, valor, texto, tipo, cor):
        imagem = "nota" if tipo == "nota" else f"moeda_{valor}"
        botao = Botao(
            self.vitrine,
            texto,
            lambda: self.inserir(valor),
            self.imagens[imagem],
            self.imagens[f"{tipo}_off"],
            cor,
        )
        self.posicionar(x, y, botao, "center")
        self.botoes_dinheiro[valor] = botao

    def criar_acoes(self):
        self.botao_comprar = Botao(
            self.vitrine,
            "Comprar",
            self.comprar,
            self.imagens["comprar"],
            self.imagens["comprar_off"],
            "white",
            12,
        )
        self.posicionar(492, 394, self.botao_comprar, "center")
        self.botao_cancelar = Botao(
            self.vitrine,
            "Cancelar",
            self.cancelar,
            self.imagens["cancelar"],
            self.imagens["cancelar_off"],
            CLARO,
            11,
        )
        self.posicionar(657, 394, self.botao_cancelar, "center")

    def atualizar(self, mensagem):
        self.valor.config(text=f"Pago: {formatar(self.maquina.pago)}")
        self.mensagem.config(text=mensagem)
        pronto = self.maquina.falta == 0
        self.botao_comprar.ativar(pronto)
        self.botao_cancelar.ativar(self.maquina.pago > 0)
        for botao in self.botoes_dinheiro.values():
            botao.ativar(not pronto)

    def mostrar_bandeja(self, titulo="", dinheiro=None):
        linhas = [titulo, descrever(dinheiro)] if dinheiro else [titulo]
        self.bandeja.config(text="\n".join(linhas))

    def inserir(self, valor):
        self.vitrine.delete("entregue")
        self.mostrar_bandeja()
        self.maquina.inserir(valor)
        if self.maquina.falta:
            self.atualizar(f"Faltam {formatar(self.maquina.falta)}")
        else:
            self.atualizar("Aperte Comprar")

    def cancelar(self):
        self.mostrar_bandeja("Dinheiro devolvido:", self.maquina.cancelar())
        self.atualizar("Compra cancelada")

    def comprar(self):
        try:
            troco = self.maquina.comprar()
        except SemTroco:
            self.mostrar_bandeja("Dinheiro devolvido:", self.maquina.cancelar())
            self.atualizar("Sem troco para esse valor")
            return
        self.vitrine.create_image(
            208, 562, image=self.imagens["lata"], tags="entregue"
        )
        if troco:
            total = sum(valor * quantidade for valor, quantidade in troco.items())
            self.mostrar_bandeja(f"Troco: {formatar(total)}", troco)
        else:
            self.mostrar_bandeja("Sem troco a receber")
        self.atualizar("Pegue seu refrigerante!")


def main():
    janela = tk.Tk()
    Tela(janela)
    janela.mainloop()


if __name__ == "__main__":
    main()

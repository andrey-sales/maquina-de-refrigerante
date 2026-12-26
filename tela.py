import tkinter as tk

from maquina import Maquina, SemTroco, descrever, formatar

FUNDO = "#1f2933"
CORPO = "#c62828"
CORPO_ESCURO = "#8e1b1b"
VIDRO = "#dff1f7"
VISOR = "#0b1f14"
VERDE = "#5dfc9b"
FONTE = "Segoe UI"

CORES = {
    10000: "#4aa3c7",
    5000: "#d9883b",
    2000: "#e3b92f",
    1000: "#c9545a",
    500: "#8d6bb0",
    200: "#4f7fc0",
    100: "#d9b65c",
    50: "#c9ccd1",
    25: "#d9b65c",
    10: "#d9b65c",
    5: "#c98a5e",
}


class Tela:
    def __init__(self, janela, maquina=None):
        self.maquina = maquina or Maquina()
        self.botoes_dinheiro = []

        janela.title("Máquina de Refrigerante")
        janela.configure(bg=FUNDO)
        janela.resizable(False, False)

        corpo = tk.Frame(janela, bg=CORPO, padx=20, pady=20)
        corpo.pack(padx=24, pady=24)

        self.criar_vitrine(corpo)
        self.criar_painel(corpo)
        self.atualizar(f"Refrigerante: {formatar(self.maquina.preco)}")

    def criar_vitrine(self, corpo):
        self.vitrine = tk.Canvas(
            corpo, width=240, height=576, bg=VIDRO, highlightthickness=0
        )
        self.vitrine.grid(row=0, column=0, padx=(0, 20))
        for linha in range(3):
            topo = 40 + linha * 140
            for coluna in range(3):
                self.desenhar_lata(36 + coluna * 64, topo)
            self.vitrine.create_rectangle(
                0, topo + 82, 240, topo + 90, fill="#8fa7b3", outline=""
            )
        self.vitrine.create_rectangle(0, 452, 240, 576, fill=CORPO_ESCURO, outline="")
        self.vitrine.create_rectangle(30, 466, 210, 562, fill="#15191d", outline="")

    def desenhar_lata(self, x, y, marca="vitrine"):
        self.vitrine.create_rectangle(
            x, y + 6, x + 40, y + 76, fill="#e53935", outline="", tags=marca
        )
        self.vitrine.create_rectangle(
            x, y + 32, x + 40, y + 48, fill="white", outline="", tags=marca
        )
        self.vitrine.create_oval(
            x, y, x + 40, y + 12, fill="#cfd8dc", outline="#90a4ae", tags=marca
        )
        self.vitrine.create_oval(
            x, y + 70, x + 40, y + 82, fill="#b0bec5", outline="", tags=marca
        )

    def criar_painel(self, corpo):
        painel = tk.Frame(corpo, bg=CORPO)
        painel.grid(row=0, column=1, sticky="n")

        visor = tk.Frame(painel, bg=VISOR, padx=14, pady=10)
        visor.pack(fill="x")
        self.valor = tk.Label(
            visor, bg=VISOR, fg=VERDE, font=("Consolas", 22, "bold"), anchor="w"
        )
        self.valor.pack(fill="x")
        self.mensagem = tk.Label(
            visor, bg=VISOR, fg=VERDE, font=(FONTE, 11), anchor="w"
        )
        self.mensagem.pack(fill="x")

        valores = sorted(self.maquina.caixa, reverse=True)
        self.criar_botoes(painel, "Notas", [v for v in valores if v >= 200])
        self.criar_botoes(painel, "Moedas", [v for v in valores if v < 200])

        acoes = tk.Frame(painel, bg=CORPO)
        acoes.pack(fill="x", pady=(16, 0))
        acoes.columnconfigure((0, 1), weight=1, uniform="acoes")
        self.botao_comprar = tk.Button(
            acoes,
            text="Comprar",
            command=self.comprar,
            fg="white",
            disabledforeground="#90a4ae",
            font=(FONTE, 12, "bold"),
            relief="flat",
            pady=6,
        )
        self.botao_comprar.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        self.botao_cancelar = tk.Button(
            acoes,
            text="Cancelar",
            command=self.cancelar,
            bg="#37474f",
            fg="white",
            disabledforeground="#90a4ae",
            font=(FONTE, 12, "bold"),
            relief="flat",
            pady=6,
        )
        self.botao_cancelar.grid(row=0, column=1, sticky="ew", padx=(4, 0))

        self.bandeja = tk.Label(
            painel,
            bg="#15191d",
            fg="white",
            font=(FONTE, 10),
            height=9,
            anchor="nw",
            justify="left",
            padx=12,
            pady=8,
        )
        self.bandeja.pack(fill="x", pady=(16, 0))

    def criar_botoes(self, painel, titulo, valores):
        tk.Label(
            painel, text=titulo, bg=CORPO, fg="white", font=(FONTE, 11, "bold")
        ).pack(anchor="w", pady=(12, 2))
        grade = tk.Frame(painel, bg=CORPO)
        grade.pack(fill="x")
        for posicao, valor in enumerate(valores):
            botao = tk.Button(
                grade,
                text=formatar(valor),
                command=lambda valor=valor: self.inserir(valor),
                bg=CORES[valor],
                fg="#111111",
                font=(FONTE, 10, "bold"),
                width=10,
                relief="flat",
                pady=4,
            )
            botao.grid(row=posicao // 3, column=posicao % 3, padx=2, pady=2)
            self.botoes_dinheiro.append(botao)

    def atualizar(self, mensagem):
        self.valor.config(text=f"Pago: {formatar(self.maquina.pago)}")
        self.mensagem.config(text=mensagem)
        pronto = self.maquina.falta == 0
        self.botao_comprar.config(
            state="normal" if pronto else "disabled",
            bg="#2e7d32" if pronto else "#37474f",
        )
        self.botao_cancelar.config(state="normal" if self.maquina.pago else "disabled")
        for botao in self.botoes_dinheiro:
            botao.config(state="disabled" if pronto else "normal")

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
        self.desenhar_lata(100, 474, "entregue")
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

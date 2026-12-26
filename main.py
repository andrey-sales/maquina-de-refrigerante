"""Máquina de refrigerante no terminal."""

from maquina import Maquina, SemTroco, ValorInvalido, formatar, ler_valor


def descrever(dinheiro):
    """Lista notas e moedas: "2 notas de R$ 2,00"."""
    linhas = []
    for valor, quantidade in sorted(dinheiro.items(), reverse=True):
        tipo = "nota" if valor >= 200 else "moeda"
        plural = "s" if quantidade > 1 else ""
        linhas.append(f"  {quantidade} {tipo}{plural} de {formatar(valor)}")
    return "\n".join(linhas)


def devolver(maquina):
    dinheiro = maquina.cancelar()
    if dinheiro:
        print("Pegue seu dinheiro de volta:")
        print(descrever(dinheiro))


def atender(maquina):
    """Atende um cliente. Devolve False quando é para desligar a máquina."""
    print(f"\nRefrigerante: {formatar(maquina.preco)}")
    while maquina.falta:
        texto = input(f"Faltam {formatar(maquina.falta)}. Insira uma nota ou moeda: ")
        comando = texto.strip().lower()
        if comando == "sair":
            devolver(maquina)
            return False
        if comando == "cancelar":
            devolver(maquina)
            print("Compra cancelada.")
            return True
        try:
            maquina.inserir(ler_valor(texto))
        except ValorInvalido:
            aceitos = ", ".join(formatar(valor) for valor in maquina.caixa)
            print(f"Nota ou moeda inválida. Aceitas: {aceitos}")

    try:
        troco = maquina.comprar()
    except SemTroco:
        print("A máquina não tem troco para esse valor.")
        devolver(maquina)
        return True

    print("Pegue seu refrigerante!")
    if troco:
        total = sum(valor * quantidade for valor, quantidade in troco.items())
        print(f"Seu troco: {formatar(total)}")
        print(descrever(troco))
    return True


def main():
    maquina = Maquina()
    print("=== Máquina de Refrigerante ===")
    print('Digite "cancelar" para desistir da compra ou "sair" para desligar.')
    try:
        while atender(maquina):
            pass
    except (EOFError, KeyboardInterrupt):
        print()
        devolver(maquina)
    print(f"Total vendido: {formatar(maquina.total_vendido)}")


if __name__ == "__main__":
    main()

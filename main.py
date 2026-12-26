from maquina import Maquina, SemTroco, ValorInvalido, descrever, formatar, ler_valor


def mostrar(dinheiro):
    for linha in descrever(dinheiro).splitlines():
        print(f"  {linha}")


def devolver(maquina):
    dinheiro = maquina.cancelar()
    if dinheiro:
        print("Pegue seu dinheiro de volta:")
        mostrar(dinheiro)


def atender(maquina):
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
        mostrar(troco)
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

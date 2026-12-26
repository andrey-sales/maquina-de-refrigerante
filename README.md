# Máquina de Refrigerante

Simulador de uma máquina de refrigerante em Python: insira notas e moedas, pegue a bebida e receba o troco.

Adaptação do [projeto original](https://github.com/salesandrey/MaquinaRefrigerante) de 2019, com o código reorganizado e o cálculo do troco refeito.

## Como rodar

Requer o [Python 3.9 ou mais novo](https://www.python.org/downloads/), sem bibliotecas externas. A janela usa o Tkinter, que já vem com o Python no Windows.

Com janela:

```bash
python tela.py
```

No terminal:

```bash
python main.py
```

No terminal, digite o valor de cada nota ou moeda, como `5` ou `0,50`. Use `cancelar` para desistir da compra e `sair` para desligar a máquina.

## Regras

- O refrigerante custa R$ 5,50.
- A máquina aceita notas de R$ 100, 50, 20, 10, 5 e 2 e moedas de R$ 1, 0,50, 0,25, 0,10 e 0,05.
- O dinheiro recebido entra no caixa e pode virar troco.
- Sem troco disponível, a venda não acontece e o dinheiro é devolvido.
- O caixa volta ao estado inicial quando o programa é reiniciado.

## Arquivos

- `maquina.py`: regras, caixa e troco
- `tela.py`: janela com Tkinter
- `imagens/`: imagens da janela
- `main.py`: interface no terminal
- `test_maquina.py` e `test_tela.py`: testes

## Testes

```bash
python -m unittest
```

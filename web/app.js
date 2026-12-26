const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";

const PONTE = `
import json
from maquina import Maquina, SemTroco, descrever, formatar

maquina = Maquina()

def estado(mensagem, titulo="", dinheiro=None, entregue=False):
    return json.dumps({
        "mensagem": mensagem,
        "pago": f"Pago: {formatar(maquina.pago)}",
        "preco": formatar(maquina.preco),
        "bandeja": "\\n".join([titulo, descrever(dinheiro)]) if dinheiro else titulo,
        "temDinheiro": maquina.pago > 0,
        "pronto": maquina.falta == 0,
        "entregue": entregue,
    })

def iniciar():
    return estado(f"Refrigerante: {formatar(maquina.preco)}")

def inserir(valor):
    maquina.inserir(valor)
    if maquina.falta:
        return estado(f"Faltam {formatar(maquina.falta)}")
    return estado("Aperte Comprar")

def cancelar(mensagem="Compra cancelada"):
    dinheiro = maquina.cancelar()
    return estado(mensagem, "Dinheiro devolvido:", dinheiro)

def comprar():
    try:
        troco = maquina.comprar()
    except SemTroco:
        return cancelar("Sem troco para esse valor")
    total = sum(valor * quantidade for valor, quantidade in troco.items())
    titulo = f"Troco: {formatar(total)}" if troco else "Sem troco a receber"
    return estado("Pegue seu refrigerante!", titulo, troco, True)
`;

const pegar = (id) => document.getElementById(id);
const botoesDinheiro = document.querySelectorAll("[data-valor]");

async function ligar() {
  const [{ loadPyodide }, codigo] = await Promise.all([
    import(`${PYODIDE}pyodide.mjs`),
    fetch("maquina.py").then((resposta) => {
      if (!resposta.ok) throw new Error(`Erro ${resposta.status}`);
      return resposta.text();
    }),
  ]);
  const python = await loadPyodide({ indexURL: PYODIDE });
  python.FS.writeFile("maquina.py", codigo);
  python.runPython(PONTE);
  return python.globals;
}

function mostrar(texto) {
  const estado = JSON.parse(texto);
  pegar("mensagem").textContent = estado.mensagem;
  pegar("pago").textContent = estado.pago;
  pegar("bandeja").textContent = estado.bandeja;
  pegar("lata").hidden = !estado.entregue;
  pegar("comprar").disabled = !estado.pronto;
  pegar("cancelar").disabled = !estado.temDinheiro;
  for (const preco of document.querySelectorAll(".preco")) {
    preco.textContent = estado.preco;
  }
  for (const botao of botoesDinheiro) botao.disabled = estado.pronto;
}

try {
  const maquina = await ligar();
  for (const botao of botoesDinheiro) {
    const valor = Number(botao.dataset.valor);
    botao.addEventListener("click", () => {
      mostrar(maquina.get("inserir")(valor));
      if (botao.disabled) pegar("comprar").focus();
    });
  }
  pegar("comprar").addEventListener("click", () => mostrar(maquina.get("comprar")()));
  pegar("cancelar").addEventListener("click", () => mostrar(maquina.get("cancelar")()));
  mostrar(maquina.get("iniciar")());
} catch (erro) {
  console.error(erro);
  pegar("mensagem").textContent = "A máquina não ligou. Recarregue a página.";
}

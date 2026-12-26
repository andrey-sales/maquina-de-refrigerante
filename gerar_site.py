import shutil
from pathlib import Path

RAIZ = Path(__file__).parent
DESTINO = RAIZ / "_site"


def gerar(destino=DESTINO):
    shutil.rmtree(destino, ignore_errors=True)
    shutil.copytree(RAIZ / "web", destino)
    shutil.copy(RAIZ / "maquina.py", destino)
    shutil.copy(RAIZ / ".github" / "social-preview.png", destino)


if __name__ == "__main__":
    gerar()
    print(f"Site gerado em {DESTINO}")

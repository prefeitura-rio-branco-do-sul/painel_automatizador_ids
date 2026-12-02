import os
import sys

# Caminho raiz do projeto
CAMINHO_BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if CAMINHO_BASE not in sys.path:
    sys.path.insert(0, CAMINHO_BASE)

from core.installer.build_base import build_nuitka_standalone


def compilar_nuitka():
    build_nuitka_standalone(
        project_root=CAMINHO_BASE,
        output_filename="InicializadorPainelIDS.exe",
        icon_rel_path="src/ui/static/images/icone.ico",
    )


if __name__ == "__main__":
    compilar_nuitka()

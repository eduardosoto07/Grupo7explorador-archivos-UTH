
from pathlib import Path


def listar_archivos(ruta, mostrar_ocultos=False):
    """Obtiene los archivos y carpetas de una ruta."""

    directorio = Path(ruta)

    archivos = []

    for elemento in directorio.iterdir():
        if not mostrar_ocultos and elemento.name.startswith("."):
            continue

        archivos.append(elemento)

    return sorted(
        archivos,
        key=lambda elemento: (
            not elemento.is_dir(),
            elemento.name.lower()
        )
    )

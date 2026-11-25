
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


def mover_seleccion(seleccion, direccion, total):
    """Mueve la seleccion sin superar los limites."""
    if total == 0:
        return 0

    nueva_posicion = seleccion + direccion

    return max(0, min(nueva_posicion, total - 1))


def entrar_directorio(elemento):
    """Devuelve la ruta si el elemento es un directorio."""
    elemento = Path(elemento)

    if elemento.is_dir():
        return elemento

    return None


def regresar_directorio(ruta):
    """Devuelve la ruta del directorio padre."""
    return Path(ruta).parent


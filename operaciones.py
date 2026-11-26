
import shutil
from pathlib import Path


def validar_destino(destino):
    """Comprueba que el destino no exista."""
    destino = Path(destino)

    if destino.exists() or destino.is_symlink():
        raise FileExistsError("El destino ya existe.")

    return destino


def copiar_archivo(origen, destino):
    """Copia archivos o directorios."""
    origen = Path(origen)
    destino = validar_destino(destino)

    if origen.is_symlink():
        destino.symlink_to(origen.readlink())

    elif origen.is_dir():
        if origen.resolve() in destino.resolve().parents:
            raise ValueError("No puedes copiar una carpeta dentro de si misma.")

        shutil.copytree(origen, destino, symlinks=True)

    else:
        shutil.copy2(origen, destino)

    return destino


def mover_archivo(origen, destino):
    """Mueve archivos o directorios."""
    origen = Path(origen)
    destino = validar_destino(destino)

    shutil.move(str(origen), str(destino))

    return destino


def renombrar_archivo(ruta, nuevo_nombre):
    """Cambia el nombre de un archivo o directorio."""
    ruta = Path(ruta)

    if not nuevo_nombre.strip() or nuevo_nombre in (".", ".."):
        raise ValueError("Nombre no valido.")

    if "/" in nuevo_nombre:
        raise ValueError("Introduce solamente un nombre.")

    destino = validar_destino(ruta.with_name(nuevo_nombre))

    ruta.rename(destino)

    return destino


def crear_carpeta(ruta):
    """Crea un nuevo directorio."""
    ruta = validar_destino(ruta)
    ruta.mkdir()

    return ruta


import shutil
from pathlib import Path


def validar_destino(destino):
    """Comprueba que el destino no exista."""
    destino = Path(destino)

    if destino.exists() or destino.is_symlink():
        raise FileExistsError("El destino ya existe.")

    return destino


def validar_origen(origen):
    """Comprueba que el elemento de origen exista."""
    origen = Path(origen)

    if not origen.exists() and not origen.is_symlink():
        raise FileNotFoundError("El elemento de origen no existe.")

    return origen


def validar_directorio(origen, destino):
    """Evita operaciones dentro del propio directorio."""
    if origen.is_dir() and not origen.is_symlink():
        ruta_origen = origen.resolve()
        ruta_destino = destino.resolve()

        if (
            ruta_origen == ruta_destino
            or ruta_origen in ruta_destino.parents
        ):
            raise ValueError(
                "No puedes copiar o mover una carpeta "
                "dentro de si misma."
            )


def copiar_archivo(origen, destino):
    """Copia archivos o directorios."""
    origen = validar_origen(origen)
    destino = validar_destino(destino)

    validar_directorio(origen, destino)

    if origen.is_symlink():
        destino.symlink_to(origen.readlink())

    elif origen.is_dir():
        shutil.copytree(
            origen,
            destino,
            symlinks=True,
        )

    else:
        shutil.copy2(origen, destino)

    return destino


def mover_archivo(origen, destino):
    """Mueve archivos o directorios de forma controlada."""
    origen = validar_origen(origen)
    destino = validar_destino(destino)

    validar_directorio(origen, destino)

    shutil.move(str(origen), str(destino))

    return destino


def renombrar_archivo(ruta, nuevo_nombre):
    """Cambia el nombre de un archivo o directorio."""
    ruta = validar_origen(ruta)

    if not nuevo_nombre.strip() or nuevo_nombre in (".", ".."):
        raise ValueError("Nombre no valido.")

    if "/" in nuevo_nombre or "\x00" in nuevo_nombre:
        raise ValueError("Introduce solamente un nombre valido.")

    if len(nuevo_nombre.encode("utf-8")) > 255:
        raise ValueError("El nombre es demasiado largo.")

    destino = validar_destino(
        ruta.with_name(nuevo_nombre)
    )

    ruta.rename(destino)

    return destino


def crear_carpeta(ruta):
    """Crea un nuevo directorio."""
    ruta = validar_destino(ruta)
    ruta.mkdir()

    return ruta

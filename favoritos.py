
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

RUTA_FAVORITOS = Path.home() / ".explorador-favoritos.json"


def cargar_favoritos(ruta=None):
    """Recupera las rutas favoritas almacenadas."""
    ruta = (
        RUTA_FAVORITOS
        if ruta is None
        else Path(ruta)
    )

    try:
        if ruta.is_symlink() or not ruta.is_file():
            return []

        datos = json.loads(
            ruta.read_text(encoding="utf-8")
        )

        if not isinstance(datos, list):
            return []

        favoritos = []

        for elemento in datos:
            if not isinstance(elemento, str):
                continue

            if not Path(elemento).is_absolute():
                continue

            if "\x00" in elemento:
                continue

            if elemento not in favoritos:
                favoritos.append(elemento)

        return favoritos

    except (OSError, ValueError):
        return []


def guardar_favoritos(favoritos, ruta=None):
    """Guarda las rutas favoritas mediante escritura atomica."""
    ruta = (
        RUTA_FAVORITOS
        if ruta is None
        else Path(ruta)
    )

    if ruta.is_symlink():
        raise ValueError(
            "El archivo de favoritos no puede ser un enlace."
        )

    if not isinstance(favoritos, list):
        raise TypeError(
            "Los favoritos deben almacenarse en una lista."
        )

    for elemento in favoritos:
        if not isinstance(elemento, str):
            raise TypeError("La ruta debe ser texto.")

        if not Path(elemento).is_absolute() or "\x00" in elemento:
            raise ValueError("Ruta favorita no valida.")

    temporal = None

    try:
        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=ruta.parent,
            prefix=".favoritos-",
            delete=False,
        ) as archivo:
            temporal = Path(archivo.name)

            json.dump(
                favoritos,
                archivo,
                indent=4,
                ensure_ascii=False,
            )

            archivo.write("\n")
            archivo.flush()
            os.fsync(archivo.fileno())

        temporal.chmod(0o600)

        os.replace(temporal, ruta)

    finally:
        if temporal is not None:
            temporal.unlink(missing_ok=True)

    return ruta


def agregar_favorito(directorio, ruta=None):
    """Agrega un directorio a las rutas favoritas."""
    directorio = Path(directorio).resolve()

    if not directorio.is_dir():
        raise ValueError(
            "Selecciona un directorio existente."
        )

    favoritos = cargar_favoritos(ruta)

    nombre = str(directorio)

    if nombre in favoritos:
        return False

    favoritos.append(nombre)

    guardar_favoritos(favoritos, ruta)

    return True


def eliminar_favorito(directorio, ruta=None):
    """Elimina un marcador sin borrar el directorio."""
    favoritos = cargar_favoritos(ruta)

    nombre = str(directorio)

    if nombre not in favoritos:
        return False

    favoritos.remove(nombre)

    guardar_favoritos(favoritos, ruta)

    return True

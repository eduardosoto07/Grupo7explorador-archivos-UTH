
import os
import stat
from pathlib import Path


def validar_permisos(permisos):
    """Valida los permisos introducidos en formato octal."""
    if not isinstance(permisos, str):
        raise TypeError("Los permisos deben ser texto.")

    if len(permisos) != 3:
        raise ValueError(
            "Introduce tres digitos, por ejemplo 644."
        )

    if any(digito not in "01234567" for digito in permisos):
        raise ValueError(
            "Los permisos solamente admiten digitos del 0 al 7."
        )

    return int(permisos, 8)


def validar_elemento(ruta):
    """Comprueba que el elemento admita cambios de permisos."""
    ruta = Path(ruta)

    if ruta.is_symlink():
        raise ValueError(
            "No se permite cambiar permisos de enlaces simbolicos."
        )

    if not ruta.exists():
        raise FileNotFoundError(
            "El elemento seleccionado no existe."
        )

    if not ruta.is_file() and not ruta.is_dir():
        raise ValueError(
            "Selecciona un archivo regular o directorio."
        )

    return ruta


def obtener_permisos(ruta):
    """Obtiene los permisos actuales en formato octal."""
    ruta = validar_elemento(ruta)

    modo = stat.S_IMODE(ruta.stat().st_mode)

    return format(modo, "03o")


def cambiar_permisos(ruta, permisos):
    """Modifica los permisos de un archivo o directorio."""
    ruta = validar_elemento(ruta)

    modo = validar_permisos(permisos)

    os.chmod(ruta, modo)

    return obtener_permisos(ruta)

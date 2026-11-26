
import os
import stat
from pathlib import Path


def calcular_tamano(ruta):
    """Calcula el tamano total del contenido de un elemento."""
    ruta = Path(ruta)

    if ruta.is_symlink():
        raise ValueError(
            "No se permite calcular enlaces simbolicos."
        )

    if not ruta.exists():
        raise FileNotFoundError(
            "El elemento seleccionado no existe."
        )

    if ruta.is_file():
        return ruta.stat().st_size

    if not ruta.is_dir():
        raise ValueError(
            "Selecciona un archivo o directorio valido."
        )

    total = 0

    def manejar_error(error):
        """Informa errores durante el recorrido."""
        raise error

    for raiz, directorios, archivos in os.walk(
        ruta,
        followlinks=False,
        onerror=manejar_error,
    ):
        base = Path(raiz)

        directorios[:] = [
            nombre
            for nombre in directorios
            if not (base / nombre).is_symlink()
        ]

        for nombre in archivos:
            archivo = base / nombre

            informacion = archivo.lstat()

            if stat.S_ISREG(informacion.st_mode):
                total += informacion.st_size

    return total

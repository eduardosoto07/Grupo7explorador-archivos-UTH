
import stat
from datetime import datetime
from pathlib import Path
from pwd import getpwuid


def formatear_tamano(tamano):
    """Convierte bytes en unidades faciles de leer."""
    for unidad in ("B", "KB", "MB", "GB", "TB"):
        if tamano < 1024 or unidad == "TB":
            return f"{tamano:.2f} {unidad}"

        tamano /= 1024


def obtener_informacion(ruta):
    """Obtiene las propiedades de un archivo."""
    archivo = Path(ruta)
    datos = archivo.stat()

    permisos = stat.filemode(datos.st_mode)[1:]

    try:
        propietario = getpwuid(datos.st_uid).pw_name
    except KeyError:
        propietario = str(datos.st_uid)

    fecha = datetime.fromtimestamp(
        datos.st_mtime
    ).strftime("%d/%m/%Y %H:%M")

    return {
        "nombre": archivo.name,
        "tamano": formatear_tamano(datos.st_size),
        "permisos": permisos,
        "propietario": propietario,
        "fecha": fecha,
    }

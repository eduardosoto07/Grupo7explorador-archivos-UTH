
import json
import os
from datetime import datetime
from pathlib import Path
from uuid import UUID, uuid4

from operaciones import mover_archivo

RUTA_PAPELERA = Path.home() / ".papelera-explorador"


def inicializar_papelera():
    """Crea y protege el directorio de la papelera."""
    if RUTA_PAPELERA.is_symlink():
        raise ValueError(
            "La papelera no puede ser un enlace simbolico."
        )

    RUTA_PAPELERA.mkdir(
        mode=0o700,
        exist_ok=True,
    )

    if not RUTA_PAPELERA.is_dir():
        raise ValueError("La ruta de papelera no es valida.")

    if RUTA_PAPELERA.stat().st_uid != os.getuid():
        raise PermissionError(
            "La papelera pertenece a otro usuario."
        )

    RUTA_PAPELERA.chmod(0o700)

    return RUTA_PAPELERA.resolve()


def enviar_papelera(ruta):
    """Traslada un elemento sin eliminarlo permanentemente."""
    origen = Path(ruta).absolute()
    papelera = inicializar_papelera()

    if not origen.exists() and not origen.is_symlink():
        raise FileNotFoundError(
            "El elemento de origen no existe."
        )

    ruta_real = origen.parent.resolve() / origen.name

    if ruta_real == papelera or papelera in ruta_real.parents:
        raise ValueError(
            "El elemento ya pertenece a la papelera."
        )

    if ruta_real in papelera.parents:
        raise ValueError(
            "No puedes mover un directorio padre de la papelera."
        )

    identificador = uuid4().hex

    contenedor = papelera / identificador
    contenedor.mkdir(mode=0o700)

    destino = contenedor / origen.name

    informacion = {
        "nombre": origen.name,
        "ruta_original": str(origen),
        "fecha_eliminacion": datetime.now().isoformat(),
        "identificador": identificador,
    }

    registro = contenedor / "informacion.json"

    if destino == registro:
        registro = contenedor / "metadatos.json"

    try:
        registro.write_text(
            json.dumps(informacion, indent=4),
            encoding="utf-8",
        )

        registro.chmod(0o600)

        mover_archivo(origen, destino)

    except (OSError, ValueError):
        if not destino.exists() and not destino.is_symlink():
            registro.unlink(missing_ok=True)
            contenedor.rmdir()

        raise

    return destino


def leer_registro(contenedor):
    """Obtiene y valida los metadatos de un elemento."""
    if contenedor.is_symlink() or not contenedor.is_dir():
        raise ValueError("Contenedor no valido.")

    for nombre in ("informacion.json", "metadatos.json"):
        registro = contenedor / nombre

        if not registro.is_file() or registro.is_symlink():
            continue

        try:
            datos = json.loads(
                registro.read_text(encoding="utf-8")
            )

            if not isinstance(datos, dict):
                continue

            nombre_archivo = datos["nombre"]

            if not isinstance(nombre_archivo, str):
                continue

            if (
                not nombre_archivo
                or nombre_archivo in (".", "..")
                or "/" in nombre_archivo
                or "\x00" in nombre_archivo
                or datos["identificador"] != contenedor.name
            ):
                continue

            if UUID(contenedor.name).hex != contenedor.name:
                continue

            datetime.fromisoformat(
                datos["fecha_eliminacion"]
            )

            original = Path(datos["ruta_original"])
            archivo = contenedor / nombre_archivo

            if not original.is_absolute():
                continue

            if original.name != nombre_archivo:
                continue

            if archivo == registro:
                continue

            if archivo.exists() or archivo.is_symlink():
                return registro, datos

        except (OSError, ValueError, KeyError, TypeError):
            continue

    raise ValueError(
        "No se encontraron metadatos validos."
    )


def listar_papelera():
    """Devuelve los elementos disponibles en la papelera."""
    papelera = inicializar_papelera()
    elementos = []

    for contenedor in papelera.iterdir():
        if contenedor.is_dir() and not contenedor.is_symlink():
            try:
                _, datos = leer_registro(contenedor)
                elementos.append(datos)

            except ValueError:
                continue

    return sorted(
        elementos,
        key=lambda elemento: elemento["fecha_eliminacion"],
        reverse=True,
    )


def restaurar_archivo(identificador):
    """Restaura un elemento a su ubicacion original."""
    if UUID(identificador).hex != identificador:
        raise ValueError("Identificador no valido.")

    papelera = inicializar_papelera()
    contenedor = papelera / identificador

    if not contenedor.is_dir() or contenedor.is_symlink():
        raise ValueError(
            "El elemento no existe en la papelera."
        )

    registro, datos = leer_registro(contenedor)

    origen = contenedor / datos["nombre"]
    destino = Path(datos["ruta_original"])

    destino_real = destino.parent.resolve() / destino.name

    if destino_real == papelera or papelera in destino_real.parents:
        raise ValueError(
            "No puedes restaurar dentro de la papelera."
        )

    if not destino.parent.is_dir():
        raise FileNotFoundError(
            "La carpeta original ya no existe."
        )

    mover_archivo(origen, destino)

    registro.unlink()
    contenedor.rmdir()

    return destino

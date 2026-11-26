
import curses
import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile

RUTA_CONFIGURACION = Path.home() / ".explorador-config.json"

CRITERIOS_VALIDOS = (
    "nombre",
    "tamano",
    "fecha",
)


@dataclass
class Configuracion:
    """Almacena las preferencias del explorador."""

    criterio: str = "nombre"
    descendente: bool = False
    mostrar_ocultos: bool = False


def cargar_configuracion(ruta=None):
    """Carga las preferencias almacenadas en JSON."""
    ruta = (
        RUTA_CONFIGURACION
        if ruta is None
        else Path(ruta)
    )

    config = Configuracion()

    try:
        if ruta.is_symlink() or not ruta.is_file():
            return config

        datos = json.loads(
            ruta.read_text(encoding="utf-8")
        )

        if not isinstance(datos, dict):
            return config

        criterio = datos.get("criterio")

        if criterio in CRITERIOS_VALIDOS:
            config.criterio = criterio

        descendente = datos.get("descendente")

        if isinstance(descendente, bool):
            config.descendente = descendente

        mostrar_ocultos = datos.get("mostrar_ocultos")

        if isinstance(mostrar_ocultos, bool):
            config.mostrar_ocultos = mostrar_ocultos

    except (OSError, ValueError):
        return Configuracion()

    return config


def guardar_configuracion(config, ruta=None):
    """Guarda las preferencias mediante escritura atomica."""
    ruta = (
        RUTA_CONFIGURACION
        if ruta is None
        else Path(ruta)
    )

    if config.criterio not in CRITERIOS_VALIDOS:
        raise ValueError("Criterio de ordenamiento no valido.")

    if not isinstance(config.descendente, bool):
        raise TypeError("Orden no valido.")

    if not isinstance(config.mostrar_ocultos, bool):
        raise TypeError("Visibilidad no valida.")

    if ruta.is_symlink():
        raise ValueError(
            "La configuracion no puede ser un enlace simbolico."
        )

    temporal = None

    try:
        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=ruta.parent,
            prefix=".config-",
            delete=False,
        ) as archivo:
            temporal = Path(archivo.name)

            json.dump(
                asdict(config),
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


def dibujar_configuracion(stdscr, config):
    """Presenta las opciones de configuracion."""
    stdscr.erase()

    alto, ancho = stdscr.getmaxyx()

    if alto < 17 or ancho < 45:
        if ancho > 1:
            stdscr.addnstr(
                0, 0, "Amplia la terminal", ancho - 1
            )

        stdscr.refresh()
        return

    orden = (
        "Descendente"
        if config.descendente
        else "Ascendente"
    )

    ocultos = (
        "Visibles"
        if config.mostrar_ocultos
        else "Ocultos"
    )

    opciones = [
        "CONFIGURACION DEL EXPLORADOR - UTH",
        "",
        "OPCIONES DE VISUALIZACION",
        "",
        "1. Ordenar por nombre",
        "2. Ordenar por tamano",
        "3. Ordenar por fecha",
        "4. Cambiar sentido del orden",
        "5. Mostrar u ocultar archivos ocultos",
        "",
        f"Criterio actual: {config.criterio}",
        f"Orden actual: {orden}",
        f"Archivos ocultos: {ocultos}",
        "",
        "ESC: Regresar al explorador",
    ]

    for fila, texto in enumerate(opciones, start=1):
        estilo = (
            curses.A_BOLD
            if fila in (1, 3)
            else curses.A_NORMAL
        )

        stdscr.addnstr(
            fila, 2, texto, ancho - 3, estilo
        )

    stdscr.refresh()


def mostrar_configuracion(stdscr, config):
    """Permite modificar las preferencias."""
    stdscr.keypad(True)

    while True:
        dibujar_configuracion(stdscr, config)

        tecla = stdscr.getch()

        if tecla in (27, ord("q"), ord("Q")):
            return config

        if tecla == ord("1"):
            config.criterio = "nombre"

        elif tecla == ord("2"):
            config.criterio = "tamano"

        elif tecla == ord("3"):
            config.criterio = "fecha"

        elif tecla == ord("4"):
            config.descendente = not config.descendente

        elif tecla == ord("5"):
            config.mostrar_ocultos = (
                not config.mostrar_ocultos
            )


import curses
from dataclasses import dataclass


@dataclass
class Configuracion:
    """Almacena las preferencias del explorador."""

    criterio: str = "nombre"
    descendente: bool = False
    mostrar_ocultos: bool = False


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


import curses
from pathlib import Path

from dialogos import confirmar_operacion
from favoritos import (
    agregar_favorito,
    cargar_favoritos,
    eliminar_favorito,
)
from navegacion import mover_seleccion


def dibujar_favoritos(
    stdscr, ruta_actual, favoritos, seleccion, mensaje
):
    """Presenta las rutas favoritas disponibles."""
    stdscr.erase()

    alto, ancho = stdscr.getmaxyx()

    if alto < 15 or ancho < 45:
        if ancho > 1:
            stdscr.addnstr(
                0, 0, "Amplia la terminal", ancho - 1
            )

        stdscr.refresh()
        return

    stdscr.addnstr(
        1, 2,
        "RUTAS FAVORITAS - UTH",
        ancho - 3,
        curses.A_BOLD,
    )

    stdscr.addnstr(
        3, 2,
        f"Directorio actual: {ruta_actual}",
        ancho - 3,
    )

    capacidad = alto - 10
    inicio = max(0, seleccion - capacidad + 1)

    if not favoritos:
        stdscr.addnstr(
            5, 2,
            "No hay rutas favoritas registradas.",
            ancho - 3,
        )

    for indice, ruta in enumerate(
        favoritos[inicio:inicio + capacidad],
        start=inicio,
    ):
        fila = indice - inicio + 5

        estilo = (
            curses.A_REVERSE
            if indice == seleccion
            else curses.A_NORMAL
        )

        stdscr.addnstr(
            fila, 2,
            f"{indice + 1}. {ruta}",
            ancho - 3,
            estilo,
        )

    stdscr.addnstr(
        alto - 5, 2,
        mensaje or f"Total de favoritos: {len(favoritos)}",
        ancho - 3,
    )

    stdscr.addnstr(
        alto - 3, 2,
        "A: Agregar actual | D: Quitar favorito",
        ancho - 3,
    )

    stdscr.addnstr(
        alto - 2, 2,
        "Flechas: Mover | ENTER: Abrir",
        ancho - 3,
    )

    stdscr.addnstr(
        alto - 1, 2,
        "ESC: Regresar al explorador",
        ancho - 3,
    )

    stdscr.refresh()


def seleccionar_favorito(stdscr, ruta_actual):
    """Permite agregar, eliminar y abrir rutas favoritas."""
    favoritos = cargar_favoritos()
    seleccion = 0
    mensaje = ""

    stdscr.keypad(True)

    while True:
        dibujar_favoritos(
            stdscr,
            ruta_actual,
            favoritos,
            seleccion,
            mensaje,
        )

        tecla = stdscr.getch()
        mensaje = ""

        if tecla in (27, ord("q"), ord("Q")):
            return None

        if tecla == curses.KEY_UP:
            seleccion = mover_seleccion(
                seleccion,
                -1,
                len(favoritos),
            )

        elif tecla == curses.KEY_DOWN:
            seleccion = mover_seleccion(
                seleccion,
                1,
                len(favoritos),
            )

        elif tecla in (ord("a"), ord("A")):
            try:
                agregado = agregar_favorito(ruta_actual)

                favoritos = cargar_favoritos()

                if agregado:
                    mensaje = "Ruta favorita guardada."
                    seleccion = len(favoritos) - 1
                else:
                    mensaje = "La ruta ya existe en favoritos."

            except (OSError, ValueError, RuntimeError) as error:
                mensaje = f"Error: {error}"

        elif tecla in (ord("d"), ord("D")):
            if not favoritos:
                mensaje = "No hay favoritos para quitar."
                continue

            ruta = favoritos[seleccion]

            if not confirmar_operacion(
                stdscr,
                f"Quitar favorito: {ruta}?",
            ):
                mensaje = "Operacion cancelada."
                continue

            try:
                eliminar_favorito(ruta)

                favoritos = cargar_favoritos()

                seleccion = mover_seleccion(
                    seleccion,
                    0,
                    len(favoritos),
                )

                mensaje = "Favorito eliminado correctamente."

            except (OSError, ValueError) as error:
                mensaje = f"Error: {error}"

        elif tecla in (10, 13, curses.KEY_ENTER):
            if not favoritos:
                mensaje = "No hay favoritos seleccionados."
                continue

            ruta = Path(favoritos[seleccion])

            if not ruta.is_dir():
                mensaje = "El directorio ya no existe o no es accesible."
                continue

            return ruta

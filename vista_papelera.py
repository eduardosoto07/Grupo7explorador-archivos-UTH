
import curses

from navegacion import mover_seleccion
from papelera import listar_papelera


def dibujar_papelera(stdscr, elementos, seleccion):
    """Dibuja los elementos disponibles en la papelera."""
    stdscr.erase()

    alto, ancho = stdscr.getmaxyx()

    if alto < 12 or ancho < 50:
        if ancho > 1:
            stdscr.addnstr(
                0, 0, "Amplia la terminal", ancho - 1
            )

        stdscr.refresh()
        return

    stdscr.addstr(
        1, 2,
        "PAPELERA SEGURA - UTH",
        curses.A_BOLD,
    )

    stdscr.addnstr(
        3, 2,
        f"Elementos disponibles: {len(elementos)}",
        ancho - 3,
    )

    capacidad = alto - 10
    inicio = max(0, seleccion - capacidad + 1)

    visibles = elementos[inicio:inicio + capacidad]

    for indice, elemento in enumerate(visibles, start=inicio):
        fila = indice - inicio + 5

        nombre = elemento["nombre"]

        estilo = (
            curses.A_REVERSE
            if indice == seleccion
            else curses.A_NORMAL
        )

        texto = nombre[:ancho - 4].ljust(ancho - 4)

        stdscr.addnstr(
            fila, 2, texto, ancho - 4, estilo
        )

    if elementos:
        datos = elementos[seleccion]

        stdscr.addnstr(
            alto - 5, 2,
            f"Origen: {datos['ruta_original']}",
            ancho - 3,
        )

        stdscr.addnstr(
            alto - 4, 2,
            f"Eliminado: {datos['fecha_eliminacion']}",
            ancho - 3,
        )

    else:
        stdscr.addstr(
            5, 2, "La papelera esta vacia."
        )

    stdscr.addnstr(
        alto - 2, 2,
        "ENTER: Seleccionar | ESC: Regresar",
        ancho - 3,
    )

    stdscr.refresh()


def seleccionar_papelera(stdscr):
    """Permite seleccionar un elemento de la papelera."""
    elementos = listar_papelera()
    seleccion = 0

    stdscr.keypad(True)

    while True:
        dibujar_papelera(
            stdscr, elementos, seleccion
        )

        tecla = stdscr.getch()

        if tecla in (27, ord("q"), ord("Q")):
            return None

        if tecla == curses.KEY_UP:
            seleccion = mover_seleccion(
                seleccion, -1, len(elementos)
            )

        elif tecla == curses.KEY_DOWN:
            seleccion = mover_seleccion(
                seleccion, 1, len(elementos)
            )

        elif (
            tecla in (10, 13, curses.KEY_ENTER)
            and elementos
        ):
            return elementos[seleccion]

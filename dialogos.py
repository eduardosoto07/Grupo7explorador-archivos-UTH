
import curses
import textwrap


def confirmar_operacion(stdscr, mensaje):
    """Solicita confirmacion antes de una operacion."""
    while True:
        alto, ancho = stdscr.getmaxyx()

        if alto < 8 or ancho < 30:
            stdscr.erase()

            if ancho > 1:
                stdscr.addnstr(
                    0, 0, "Amplia la terminal", ancho - 1
                )

            stdscr.refresh()
            tecla = stdscr.getch()

            if tecla in (ord("q"), ord("Q"), 27):
                return False

            continue

        ancho_ventana = min(76, ancho - 4)

        lineas = textwrap.wrap(
            mensaje, width=ancho_ventana - 4
        )

        alto_ventana = len(lineas) + 5

        if alto_ventana > alto:
            stdscr.erase()
            stdscr.addnstr(
                0, 0, "Amplia la terminal", ancho - 1
            )
            stdscr.refresh()

            if stdscr.getch() in (ord("q"), ord("Q"), 27):
                return False

            continue

        fila = (alto - alto_ventana) // 2
        columna = (ancho - ancho_ventana) // 2

        ventana = curses.newwin(
            alto_ventana, ancho_ventana, fila, columna
        )

        ventana.keypad(True)
        ventana.box()

        ventana.addnstr(
            0, 2, "CONFIRMAR OPERACION",
            ancho_ventana - 4
        )

        for posicion, linea in enumerate(lineas, start=2):
            ventana.addnstr(
                posicion, 2, linea, ancho_ventana - 4
            )

        ventana.addnstr(
            alto_ventana - 2, 2,
            "S: Confirmar | N: Cancelar",
            ancho_ventana - 4
        )

        ventana.refresh()
        tecla = ventana.getch()

        if tecla in (ord("s"), ord("S")):
            return True

        if tecla in (ord("n"), ord("N"), ord("q"), ord("Q"), 27):
            return False

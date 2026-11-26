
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


def solicitar_texto(stdscr, titulo, mensaje):
    """Solicita texto mediante una ventana interactiva."""
    texto = ""

    while True:
        alto, ancho = stdscr.getmaxyx()

        if alto < 10 or ancho < 35:
            stdscr.erase()

            if ancho > 1:
                stdscr.addnstr(
                    0, 0, "Amplia la terminal", ancho - 1
                )

            stdscr.refresh()

            if stdscr.getch() == 27:
                return None

            continue

        alto_ventana = 8
        ancho_ventana = min(76, ancho - 4)

        fila = (alto - alto_ventana) // 2
        columna = (ancho - ancho_ventana) // 2

        ventana = curses.newwin(
            alto_ventana, ancho_ventana, fila, columna
        )

        ventana.keypad(True)
        ventana.box()

        ventana.addnstr(
            0, 2, titulo, ancho_ventana - 4
        )

        ventana.addnstr(
            2, 2, mensaje, ancho_ventana - 4
        )

        capacidad = ancho_ventana - 5
        visible = texto[-capacidad:]

        ventana.addnstr(
            4, 2,
            visible.ljust(capacidad),
            capacidad,
            curses.A_REVERSE
        )

        ventana.addnstr(
            6, 2,
            "ENTER: Aceptar | ESC: Cancelar",
            ancho_ventana - 4
        )

        ventana.refresh()

        tecla = ventana.get_wch()

        if tecla in ("\n", "\r", curses.KEY_ENTER):
            return texto.strip()

        if tecla == "\x1b":
            return None

        if tecla in (curses.KEY_BACKSPACE, "\x7f", "\b"):
            texto = texto[:-1]

        elif (
            isinstance(tecla, str)
            and tecla.isprintable()
            and len(texto) < 255
        ):
            texto += tecla

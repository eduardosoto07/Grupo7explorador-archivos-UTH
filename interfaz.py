
import curses


def configurar_interfaz():
    """Configura los colores y el cursor."""
    curses.curs_set(0)
    curses.start_color()

    curses.init_pair(
        1, curses.COLOR_CYAN, curses.COLOR_BLACK
    )


def mostrar_bienvenida(stdscr):
    """Dibuja la pantalla de bienvenida."""
    stdscr.erase()

    alto, ancho = stdscr.getmaxyx()

    mensajes = [
        (1, "EXPLORADOR DE ARCHIVOS", curses.color_pair(1)),
        (3, "Proyecto Equipo 7 - UTH", 0),
        (5, "Bienvenido al sistema", 0),
        (7, "Presiona Q para salir", 0),
    ]

    for fila, texto, estilo in mensajes:
        if fila < alto and ancho > 3:
            stdscr.addnstr(
                fila, 2, texto, ancho - 3, estilo
            )

    stdscr.refresh()

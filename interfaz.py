
import curses


def configurar_interfaz():
    """Configura los colores y el cursor."""
    curses.curs_set(0)
    curses.start_color()

    curses.init_pair(1, curses.COLOR_CYAN, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_WHITE, curses.COLOR_BLACK)


def dibujar_panel(alto, ancho, fila, columna, titulo, activo):
    """Crea y dibuja un panel independiente."""
    ventana = curses.newwin(alto, ancho, fila, columna)

    color = curses.color_pair(1 if activo else 2)

    ventana.attron(color)
    ventana.box()
    ventana.addnstr(0, 2, titulo, ancho - 4)
    ventana.attroff(color)

    ventana.refresh()


def mostrar_paneles(stdscr, panel_activo):
    """Organiza los dos paneles en la terminal."""
    stdscr.erase()

    alto, ancho = stdscr.getmaxyx()

    if alto < 10 or ancho < 50:
        if ancho > 1:
            stdscr.addnstr(0, 0, "Amplia la terminal", ancho - 1)
        stdscr.refresh()
        return

    ancho_panel = ancho // 2
    alto_panel = alto - 4

    stdscr.addstr(
        0, 2, "EXPLORADOR DE ARCHIVOS - UTH",
        curses.color_pair(1)
    )

    stdscr.addstr(
        alto - 2, 2,
        "TAB: Cambiar panel | Q: Salir"
    )

    stdscr.refresh()

    dibujar_panel(
        alto_panel, ancho_panel, 2, 0,
        "Panel izquierdo", panel_activo == 0
    )

    dibujar_panel(
        alto_panel, ancho - ancho_panel, 2, ancho_panel,
        "Panel derecho", panel_activo == 1
    )

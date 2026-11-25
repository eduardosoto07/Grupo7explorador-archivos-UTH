
import curses

from interfaz import configurar_interfaz, mostrar_paneles


def main(stdscr):
    """Controla la ejecución principal del explorador."""
    configurar_interfaz()

    panel_activo = 0

    while True:
        mostrar_paneles(stdscr, panel_activo)

        tecla = stdscr.getch()

        if tecla in (ord("q"), ord("Q")):
            break

        elif tecla == 9:
            panel_activo = 1 - panel_activo


if __name__ == "__main__":
    curses.wrapper(main)

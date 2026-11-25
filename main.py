
import curses

from interfaz import configurar_interfaz, mostrar_bienvenida


def main(stdscr):
    """Controla la ejecución principal del programa."""
    configurar_interfaz()

    while True:
        mostrar_bienvenida(stdscr)

        tecla = stdscr.getch()

        if tecla in (ord("q"), ord("Q")):
            break


if __name__ == "__main__":
    curses.wrapper(main)

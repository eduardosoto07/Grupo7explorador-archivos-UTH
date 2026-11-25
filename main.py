
import curses


def main(stdscr):
    curses.curs_set(0)
    curses.start_color()

    curses.init_pair(1, curses.COLOR_CYAN, curses.COLOR_BLACK)

    while True:
        stdscr.clear()

        stdscr.addstr(1, 2, "EXPLORADOR DE ARCHIVOS", curses.color_pair(1))
        stdscr.addstr(3, 2, "Proyecto Equipo 7 - UTH")
        stdscr.addstr(5, 2, "Bienvenido al sistema")
        stdscr.addstr(7, 2, "Presiona Q para salir")

        stdscr.refresh()

        tecla = stdscr.getch()

        if tecla in (ord("q"), ord("Q")):
            break


if __name__ == "__main__":
    curses.wrapper(main)

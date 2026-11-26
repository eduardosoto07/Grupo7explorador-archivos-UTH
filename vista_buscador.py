
import curses
from pathlib import Path

from navegacion import mover_seleccion


def dibujar_resultados(
    stdscr, ruta, consulta, resultados, seleccion
):
    """Muestra los resultados de la busqueda."""
    stdscr.erase()

    alto, ancho = stdscr.getmaxyx()

    if alto < 12 or ancho < 50:
        if ancho > 1:
            stdscr.addnstr(
                0, 0, "Amplia la terminal", ancho - 1
            )

        stdscr.refresh()
        return

    stdscr.addnstr(
        1, 2,
        "BUSCADOR DE ARCHIVOS - UTH",
        ancho - 3,
        curses.A_BOLD,
    )

    stdscr.addnstr(
        3, 2,
        f"Ruta: {ruta}",
        ancho - 3,
    )

    stdscr.addnstr(
        4, 2,
        f"Busqueda: {consulta}",
        ancho - 3,
    )

    stdscr.addnstr(
        5, 2,
        f"Resultados encontrados: {len(resultados)}",
        ancho - 3,
    )

    capacidad = alto - 11

    inicio = max(
        0, seleccion - capacidad + 1
    )

    visibles = resultados[inicio:inicio + capacidad]

    for indice, elemento in enumerate(
        visibles, start=inicio
    ):
        fila = indice - inicio + 7

        prefijo = (
            "[DIR] " if elemento.is_dir() else "[FILE] "
        )

        nombre = str(elemento.relative_to(ruta))

        texto = prefijo + nombre

        estilo = (
            curses.A_REVERSE
            if indice == seleccion
            else curses.A_NORMAL
        )

        stdscr.addnstr(
            fila,
            2,
            texto[:ancho - 4].ljust(ancho - 4),
            ancho - 4,
            estilo,
        )

    if resultados:
        stdscr.addnstr(
            alto - 4, 2,
            f"Seleccion: {seleccion + 1}/{len(resultados)}",
            ancho - 3,
        )

        stdscr.addnstr(
            alto - 3, 2,
            str(resultados[seleccion]),
            ancho - 3,
        )

    else:
        stdscr.addnstr(
            7, 2,
            "No se encontraron coincidencias.",
            ancho - 3,
        )

    stdscr.addnstr(
        alto - 2, 2,
        "Flechas: Mover | ENTER: Seleccionar | ESC: Regresar",
        ancho - 3,
    )

    stdscr.refresh()


def seleccionar_resultado(
    stdscr, ruta, consulta, resultados
):
    """Permite seleccionar un resultado de busqueda."""
    ruta = Path(ruta)
    seleccion = 0

    stdscr.keypad(True)

    while True:
        dibujar_resultados(
            stdscr,
            ruta,
            consulta,
            resultados,
            seleccion,
        )

        tecla = stdscr.getch()

        if tecla in (27, ord("q"), ord("Q")):
            return None

        if tecla == curses.KEY_UP:
            seleccion = mover_seleccion(
                seleccion,
                -1,
                len(resultados),
            )

        elif tecla == curses.KEY_DOWN:
            seleccion = mover_seleccion(
                seleccion,
                1,
                len(resultados),
            )

        elif (
            tecla in (10, 13, curses.KEY_ENTER)
            and resultados
        ):
            return resultados[seleccion]

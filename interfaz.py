
import curses

from utilidades import obtener_informacion


def configurar_interfaz():
    """Configura los colores y el cursor."""
    curses.curs_set(0)
    curses.start_color()

    curses.init_pair(1, curses.COLOR_CYAN, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_WHITE, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_BLACK, curses.COLOR_CYAN)


def dibujar_archivos(ventana, archivos, seleccion, activo):
    """Muestra los archivos y resalta el seleccionado."""
    alto, ancho = ventana.getmaxyx()

    capacidad = alto - 4
    inicio = max(0, seleccion - capacidad + 1)

    visibles = archivos[inicio:inicio + capacidad]

    for indice, archivo in enumerate(visibles, start=inicio):
        fila = indice - inicio + 3

        if archivo.is_dir():
            nombre = f"[DIR] {archivo.name}"
            color = curses.color_pair(1)
        else:
            nombre = archivo.name
            color = curses.color_pair(2)

        if activo and indice == seleccion:
            color = curses.color_pair(3)

        texto = nombre[:ancho - 4].ljust(ancho - 4)

        ventana.addnstr(fila, 2, texto, ancho - 4, color)


def dibujar_panel(alto, ancho, fila, columna,
                  titulo, activo, ruta, archivos, seleccion):
    """Crea un panel y muestra su contenido."""
    ventana = curses.newwin(alto, ancho, fila, columna)

    color = curses.color_pair(1 if activo else 2)

    ventana.attron(color)
    ventana.box()
    ventana.addnstr(0, 2, titulo, ancho - 4)
    ventana.attroff(color)

    ventana.addnstr(1, 2, str(ruta), ancho - 4)

    dibujar_archivos(ventana, archivos, seleccion, activo)

    ventana.refresh()


def dibujar_propiedades(alto, ancho, fila, archivo):
    """Muestra las propiedades del archivo seleccionado."""
    ventana = curses.newwin(alto, ancho, fila, 0)

    ventana.box()

    ventana.addnstr(
        0, 2, "PROPIEDADES DEL ARCHIVO",
        ancho - 4, curses.color_pair(1)
    )

    if archivo is None:
        ventana.addnstr(
            1, 2, "No hay archivos disponibles", ancho - 4
        )

    else:
        try:
            datos = obtener_informacion(archivo)

            lineas = [
                f"Nombre: {datos['nombre']}",
                f"Tamano: {datos['tamano']}",
                f"Permisos: {datos['permisos']}",
                f"Propietario: {datos['propietario']}",
                f"Modificado: {datos['fecha']}",
            ]

            for fila_texto, texto in enumerate(lineas, start=1):
                ventana.addnstr(
                    fila_texto, 2, texto, ancho - 4
                )

        except OSError:
            ventana.addnstr(
                1, 2, "No se pudieron obtener las propiedades",
                ancho - 4
            )

    ventana.refresh()


def mostrar_paneles(stdscr, panel_activo, rutas,
                     archivos, selecciones):
    """Organiza los paneles y las propiedades."""
    stdscr.erase()

    alto, ancho = stdscr.getmaxyx()

    if alto < 18 or ancho < 50:
        if ancho > 1:
            stdscr.addnstr(
                0, 0, "Amplia la terminal", ancho - 1
            )

        stdscr.refresh()
        return

    ancho_panel = ancho // 2
    alto_panel = alto - 11

    stdscr.addstr(
        0, 2, "EXPLORADOR DE ARCHIVOS - UTH",
        curses.color_pair(1)
    )

    stdscr.addnstr(
        alto - 2, 2,
        "Flechas: Mover | ENTER: Abrir | "
        "BACKSPACE: Regresar | TAB | Q: Salir",
        ancho - 3
    )

    stdscr.refresh()

    dibujar_panel(
        alto_panel, ancho_panel, 2, 0,
        "Panel izquierdo", panel_activo == 0,
        rutas[0], archivos[0], selecciones[0]
    )

    dibujar_panel(
        alto_panel, ancho - ancho_panel, 2, ancho_panel,
        "Panel derecho", panel_activo == 1,
        rutas[1], archivos[1], selecciones[1]
    )

    archivo = None

    if archivos[panel_activo]:
        archivo = archivos[panel_activo][
            selecciones[panel_activo]
        ]

    dibujar_propiedades(7, ancho, alto - 9, archivo)
